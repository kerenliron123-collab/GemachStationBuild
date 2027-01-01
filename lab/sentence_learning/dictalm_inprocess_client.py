"""Fail-closed in-process adapter for the pinned DictaLM research runtime.

This module deliberately does not load checkpoints. A caller must inject the
already-loaded model/tokenizer and attest the exact model revision, tokenizer
chat-template hash, and loaded dtype. Inference is denied unless an external
per-call authorization guard explicitly approves it.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Callable, Mapping


PINNED_MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
PINNED_MODEL_REVISION = "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494"
PINNED_CHAT_TEMPLATE_SHA256 = "00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784"
PINNED_GENERATION_CONFIG_BLOB = "935d4672a1c3de1e488bdfa7a5d08109448481b4"
PINNED_EOS_TOKEN_IDS = (151645, 151643)


@dataclass(frozen=True)
class DictaLMInProcessConfig:
    model_id: str = PINNED_MODEL_ID
    model_revision: str = PINNED_MODEL_REVISION
    chat_template_sha256: str = PINNED_CHAT_TEMPLATE_SHA256
    generation_config_blob: str = PINNED_GENERATION_CONFIG_BLOB
    device: str = "cuda:0"
    precision: str = "float16"
    do_sample: bool = True
    top_p: float = 0.95
    top_k: int = 20
    seed: int = 42
    max_new_tokens: int = 1800
    eos_token_ids: tuple[int, ...] = PINNED_EOS_TOKEN_IDS

    def validate(self) -> None:
        if self.model_id != PINNED_MODEL_ID:
            raise ValueError("Only the pinned DictaLM model ID is permitted.")
        if self.model_revision != PINNED_MODEL_REVISION:
            raise ValueError("Only the pinned DictaLM model revision is permitted.")
        if self.chat_template_sha256 != PINNED_CHAT_TEMPLATE_SHA256:
            raise ValueError("The tokenizer chat-template hash does not match the pinned contract.")
        if self.generation_config_blob != PINNED_GENERATION_CONFIG_BLOB:
            raise ValueError("The model generation-config blob does not match the pinned contract.")
        if self.precision != "float16":
            raise ValueError("The proposed T4 runtime contract currently requires float16.")
        if self.device != "cuda:0":
            raise ValueError("The proposed research runtime is pinned to the single device cuda:0.")
        if self.do_sample is not True or self.top_p != 0.95 or self.top_k != 20:
            raise ValueError("Sampling parameters differ from the pinned runtime contract.")
        if self.seed != 42 or self.max_new_tokens != 1800:
            raise ValueError("Seed or max_new_tokens differs from the pinned runtime contract.")
        if tuple(self.eos_token_ids) != PINNED_EOS_TOKEN_IDS:
            raise ValueError("EOS token IDs differ from the pinned runtime contract.")


class DictaLMInProcessClient:
    """Implements the existing complete(system, user, temperature) shape.

    A source identity (ID + exact source text SHA-256) is bound at construction.
    permission_gate.authorize(source_id, source_text_sha256) is evaluated for
    every request. The gate must read the canonical permission record and
    independent source/Blind/split/runtime gate state; prompts cannot select
    or spoof the source permission.

    The model, tokenizer and torch module are injected so unit tests can use
    fakes. This class never downloads weights or creates a Trainer/optimizer.
    """

    def __init__(
        self,
        *,
        model: Any,
        tokenizer: Any,
        torch_module: Any,
        loaded_model_id: str,
        loaded_revision: str,
        loaded_precision: str,
        tokenizer_chat_template_sha256: str,
        source_id: str,
        source_text: str,
        source_text_sha256: str,
        permission_gate: Any | None = None,
        config: DictaLMInProcessConfig | None = None,
    ) -> None:
        self.config = config or DictaLMInProcessConfig()
        self.config.validate()
        if loaded_model_id != self.config.model_id:
            raise ValueError("Loaded model ID does not match the pinned contract.")
        if loaded_revision != self.config.model_revision:
            raise ValueError("Loaded checkpoint revision does not match the pinned contract.")
        if loaded_precision.casefold().replace("torch.", "") != self.config.precision:
            raise ValueError("Loaded model precision does not match the proposed T4 FP16 contract.")
        if tokenizer_chat_template_sha256 != self.config.chat_template_sha256:
            raise ValueError("Loaded tokenizer chat-template hash does not match the pinned contract.")

        observed_model_dtype = getattr(model, "dtype", None)
        if observed_model_dtype is not None:
            normalized_dtype = str(observed_model_dtype).casefold().replace("torch.", "")
            if normalized_dtype != self.config.precision:
                raise ValueError("The injected model dtype disagrees with the loaded-precision attestation.")
        self.model = model
        eval_method = getattr(self.model, "eval", None)
        if not callable(eval_method):
            raise TypeError("The injected model must expose eval() for deterministic inference mode.")
        eval_method()
        if getattr(self.model, "training", False) is True:
            raise RuntimeError("The injected model remained in training mode after eval().")
        self.tokenizer = tokenizer
        self.torch = torch_module
        self.model_id = self.config.model_id
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("A non-empty, exact source_id is required.")
        if not isinstance(source_text, str) or not source_text:
            raise ValueError("The exact source_text must be supplied and non-empty.")
        computed_source_sha256 = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
        if source_text_sha256 != computed_source_sha256:
            raise ValueError("The supplied source_text_sha256 does not match the exact source_text.")
        self.source_id = source_id
        self.source_text = source_text
        self.source_text_sha256 = computed_source_sha256
        self.permission_gate = permission_gate
        self.last_metadata: dict[str, Any] = {}

    def _rng_devices(self) -> list[int]:
        if self.config.device.startswith("cuda:"):
            return [int(self.config.device.split(":", 1)[1])]
        return []

    @staticmethod
    def _canonical_hash(value: Mapping[str, Any]) -> str:
        encoded = json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    @staticmethod
    def _decode_generated_tokens(sequence: Any, prompt_token_count: int) -> list[int]:
        if hasattr(sequence, "detach"):
            sequence = sequence.detach()
        if hasattr(sequence, "cpu"):
            sequence = sequence.cpu()
        if hasattr(sequence, "tolist"):
            sequence = sequence.tolist()
        return list(sequence[prompt_token_count:])

    def complete(self, system: str, user: str, temperature: float = 0.2) -> str:
        if self.source_text not in str(user):
            raise PermissionError(
                "DictaLM request does not contain the exact source text bound to this client."
            )
        authorize = getattr(self.permission_gate, "authorize", None)
        if not callable(authorize):
            raise PermissionError(
                "DictaLM in-process inference is disabled: no source-bound permission gate."
            )
        try:
            authorized = authorize(self.source_id, self.source_text_sha256)
        except Exception as exc:
            raise PermissionError(
                "DictaLM in-process inference is disabled: source permission check failed."
            ) from exc
        if authorized is not True:
            raise PermissionError(
                "DictaLM in-process inference is disabled for this exact source and text hash."
            )
        temperature = float(temperature)
        if not 0.0 < temperature <= 2.0:
            raise ValueError("Temperature must be greater than 0 and no more than 2.")

        messages = [
            {"role": "system", "content": str(system)},
            {"role": "user", "content": str(user)},
        ]
        encoded = self.tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
        )
        if not isinstance(encoded, Mapping) or "input_ids" not in encoded:
            raise RuntimeError("Tokenizer did not return a mapping containing input_ids.")
        model_inputs = {
            key: value.to(self.config.device) if hasattr(value, "to") else value
            for key, value in encoded.items()
        }
        prompt_token_count = int(model_inputs["input_ids"].shape[-1])
        pad_token_id = getattr(self.tokenizer, "pad_token_id", None)
        if pad_token_id is None:
            pad_token_id = self.config.eos_token_ids[0]
        generation_kwargs = {
            "do_sample": self.config.do_sample,
            "temperature": temperature,
            "top_p": self.config.top_p,
            "top_k": self.config.top_k,
            "max_new_tokens": self.config.max_new_tokens,
            "eos_token_id": list(self.config.eos_token_ids),
            "pad_token_id": pad_token_id,
        }
        envelope = {
            "schema_version": 1,
            "engine": "transformers-in-process",
            "model_id": self.config.model_id,
            "model_revision": self.config.model_revision,
            "chat_template_sha256": self.config.chat_template_sha256,
            "generation_config_blob": self.config.generation_config_blob,
            "source": {
                "source_id": self.source_id,
                "source_text_sha256": self.source_text_sha256,
                "scope": "inference_for_new_blind_study_only",
            },
            "messages": messages,
            "generation": {
                **generation_kwargs,
                "seed": self.config.seed,
                "precision": self.config.precision,
                "device": self.config.device,
            },
        }
        envelope_sha256 = self._canonical_hash(envelope)

        with self.torch.random.fork_rng(devices=self._rng_devices()):
            # Seed only CPU plus the selected CUDA device. torch.manual_seed()
            # also seeds every visible CUDA device, which would mutate RNG state
            # outside this one-device fork on a multi-GPU host.
            self.torch.random.default_generator.manual_seed(self.config.seed)
            if self.config.device.startswith("cuda:"):
                cuda_index = self._rng_devices()[0]
                with self.torch.cuda.device(cuda_index):
                    self.torch.cuda.manual_seed(self.config.seed)
            with self.torch.inference_mode():
                generated = self.model.generate(**model_inputs, **generation_kwargs)

        try:
            sequence = generated[0]
        except (IndexError, KeyError, TypeError) as exc:
            raise RuntimeError("Transformers generate() returned no first sequence.") from exc
        new_tokens = self._decode_generated_tokens(sequence, prompt_token_count)
        decoded = self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        if not decoded:
            raise RuntimeError("DictaLM returned an empty response.")
        try:
            parsed = json.loads(decoded)
        except json.JSONDecodeError as exc:
            raise RuntimeError("DictaLM response is not valid JSON; refusing non-JSON output.") from exc
        if not isinstance(parsed, dict):
            raise RuntimeError("DictaLM response must be a JSON object.")

        self.last_metadata = {
            "request_envelope_sha256": envelope_sha256,
            "source_id": self.source_id,
            "source_text_sha256": self.source_text_sha256,
            "model_id": self.config.model_id,
            "model_revision": self.config.model_revision,
            "chat_template_sha256": self.config.chat_template_sha256,
            "generation_config_blob": self.config.generation_config_blob,
            "device": self.config.device,
            "precision_attested_by_loader": self.config.precision,
            "temperature": temperature,
            "top_p": self.config.top_p,
            "top_k": self.config.top_k,
            "seed": self.config.seed,
            "do_sample": self.config.do_sample,
            "max_new_tokens": self.config.max_new_tokens,
            "eos_token_ids": list(self.config.eos_token_ids),
            "structured_output": "strict_json_post_validation",
        }
        return json.dumps(parsed, ensure_ascii=False, separators=(",", ":"))
