"""Mock-only tests: no Transformers import, checkpoint load, GPU, or real inference."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import unittest

from dictalm_inprocess_client import (
    DictaLMInProcessClient,
    DictaLMInProcessConfig,
    PINNED_CHAT_TEMPLATE_SHA256,
    PINNED_MODEL_ID,
    PINNED_MODEL_REVISION,
)


class FakeTensor:
    def __init__(self, values):
        self.values = values
        self.shape = (1, len(values))

    def to(self, _device):
        return self

    def __getitem__(self, index):
        return self.values[index]


class FakeTokenizer:
    pad_token_id = 0

    def __init__(self, response):
        self.response = response
        self.last_messages = None

    def apply_chat_template(self, messages, **kwargs):
        self.last_messages = messages
        assert kwargs == {
            "tokenize": True,
            "add_generation_prompt": True,
            "return_tensors": "pt",
            "return_dict": True,
        }
        return {
            "input_ids": FakeTensor([1, 2, 3, 4]),
            "attention_mask": FakeTensor([1, 1, 1, 1]),
        }

    def decode(self, token_ids, skip_special_tokens=True):
        assert skip_special_tokens is True
        return self.response


class FakeModel:
    dtype = "torch.float16"

    def __init__(self):
        self.calls = []
        self.training = True

    def eval(self):
        self.training = False
        return self

    def generate(self, **kwargs):
        self.calls.append(kwargs)
        return [[1, 2, 3, 4, 99, 100]]


class FakeTorch:
    class random:
        seen_devices = None

        class default_generator:
            @staticmethod
            def manual_seed(seed):
                FakeTorch.seeds.append(("cpu", seed))

        @staticmethod
        @contextmanager
        def fork_rng(devices):
            FakeTorch.random.seen_devices = devices
            yield

    class cuda:
        class device:
            def __init__(self, index):
                self.index = index

            def __enter__(self):
                FakeTorch.cuda.selected_device = self.index

            def __exit__(self, *_args):
                return False

        selected_device = None
        seeds = []

        @staticmethod
        def manual_seed(seed):
            FakeTorch.cuda.seeds.append(seed)

    @staticmethod
    @contextmanager
    def inference_mode():
        yield

    seeds = []


class FakePermissionGate:
    def __init__(self, allowed=True):
        self.allowed = allowed
        self.calls = []

    def authorize(self, source_id, source_text_sha256):
        self.calls.append((source_id, source_text_sha256))
        return self.allowed


SOURCE_ID = "rambam-blind-candidate-mock-001"
SOURCE_TEXT = "נוסח מקור מדומה לבדיקת הרשאה"
SOURCE_SHA256 = hashlib.sha256(SOURCE_TEXT.encode("utf-8")).hexdigest()


class DictaLMInProcessClientTests(unittest.TestCase):
    def setUp(self):
        FakeTorch.seeds = []
        FakeTorch.cuda.seeds = []
        FakeTorch.cuda.selected_device = None
        self.model = FakeModel()
        self.tokenizer = FakeTokenizer('{"candidates":[{"text":"נוסח"}]}')
        self.permission_gate = FakePermissionGate(True)
        self.client = DictaLMInProcessClient(
            model=self.model,
            tokenizer=self.tokenizer,
            torch_module=FakeTorch,
            loaded_model_id=PINNED_MODEL_ID,
            loaded_revision=PINNED_MODEL_REVISION,
            loaded_precision="torch.float16",
            tokenizer_chat_template_sha256=PINNED_CHAT_TEMPLATE_SHA256,
            source_id=SOURCE_ID,
            source_text=SOURCE_TEXT,
            source_text_sha256=SOURCE_SHA256,
            permission_gate=self.permission_gate,
        )

    def test_denies_inference_without_external_authorization_guard(self):
        client = DictaLMInProcessClient(
            model=self.model,
            tokenizer=self.tokenizer,
            torch_module=FakeTorch,
            loaded_model_id=PINNED_MODEL_ID,
            loaded_revision=PINNED_MODEL_REVISION,
            loaded_precision="float16",
            tokenizer_chat_template_sha256=PINNED_CHAT_TEMPLATE_SHA256,
            source_id=SOURCE_ID,
            source_text=SOURCE_TEXT,
            source_text_sha256=SOURCE_SHA256,
            permission_gate=None,
        )
        with self.assertRaises(PermissionError):
            client.complete("system", "user", temperature=0.45)
        self.assertEqual(self.model.calls, [])

    def test_denies_prompt_without_the_bound_source_text(self):
        with self.assertRaisesRegex(PermissionError, "does not contain the exact source text"):
            self.client.complete("system", "different source text", temperature=0.45)
        self.assertEqual(self.model.calls, [])
        self.assertEqual(self.permission_gate.calls, [])

    def test_denies_source_when_permission_gate_returns_false(self):
        self.client.permission_gate.allowed = False
        with self.assertRaises(PermissionError):
            self.client.complete("system", f"source: {SOURCE_TEXT}; user", temperature=0.45)
        self.assertEqual(self.model.calls, [])
        self.assertIsNone(self.tokenizer.last_messages)

    def test_binds_exact_source_identity_and_hash(self):
        self.client.complete("system", f"source: {SOURCE_TEXT}; user", temperature=0.45)
        self.assertEqual(self.permission_gate.calls, [(SOURCE_ID, SOURCE_SHA256)])
        self.assertEqual(self.client.last_metadata["source_id"], SOURCE_ID)
        self.assertEqual(self.client.last_metadata["source_text_sha256"], SOURCE_SHA256)

    def test_rejects_mismatched_source_text_hash_at_construction(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            DictaLMInProcessClient(
                model=self.model,
                tokenizer=self.tokenizer,
                torch_module=FakeTorch,
                loaded_model_id=PINNED_MODEL_ID,
                loaded_revision=PINNED_MODEL_REVISION,
                loaded_precision="float16",
                tokenizer_chat_template_sha256=PINNED_CHAT_TEMPLATE_SHA256,
                source_id=SOURCE_ID,
                source_text=SOURCE_TEXT,
                source_text_sha256="b" * 64,
                permission_gate=FakePermissionGate(True),
            )

    def test_uses_pinned_sampling_and_validates_json(self):
        result = self.client.complete("system", f"source: {SOURCE_TEXT}; user", temperature=0.45)
        self.assertEqual(json.loads(result), {"candidates": [{"text": "נוסח"}]})
        call = self.model.calls[-1]
        self.assertEqual(call["temperature"], 0.45)
        self.assertEqual(call["top_p"], 0.95)
        self.assertEqual(call["top_k"], 20)
        self.assertEqual(call["do_sample"], True)
        self.assertEqual(call["max_new_tokens"], 1800)
        self.assertEqual(call["eos_token_id"], [151645, 151643])
        self.assertEqual(FakeTorch.seeds[-1], ("cpu", 42))
        self.assertEqual(FakeTorch.cuda.seeds[-1], 42)
        self.assertEqual(FakeTorch.cuda.selected_device, 0)
        self.assertEqual(FakeTorch.random.seen_devices, [0])
        self.assertFalse(self.model.training)
        self.assertEqual(self.client.last_metadata["structured_output"], "strict_json_post_validation")
        self.assertEqual(len(self.client.last_metadata["request_envelope_sha256"]), 64)

    def test_envelope_hash_is_repeatable_for_same_request(self):
        self.client.complete("system", f"source: {SOURCE_TEXT}; same user", temperature=0.45)
        first = self.client.last_metadata["request_envelope_sha256"]
        self.client.complete("system", f"source: {SOURCE_TEXT}; same user", temperature=0.45)
        second = self.client.last_metadata["request_envelope_sha256"]
        self.assertEqual(first, second)

    def test_envelope_hash_changes_with_arm_prompt(self):
        self.client.complete("system", f"source: {SOURCE_TEXT}; baseline", temperature=0.45)
        baseline = self.client.last_metadata["request_envelope_sha256"]
        self.client.complete("system", f"source: {SOURCE_TEXT}; memory", temperature=0.45)
        memory = self.client.last_metadata["request_envelope_sha256"]
        self.assertNotEqual(baseline, memory)

    def test_reviewer_temperature_override_is_preserved(self):
        self.client.complete("review system", f"source_text: {SOURCE_TEXT}; review user", temperature=0.05)
        self.assertEqual(self.model.calls[-1]["temperature"], 0.05)
        self.assertEqual(self.client.last_metadata["temperature"], 0.05)

    def test_rejects_non_json_response(self):
        self.tokenizer.response = "not json"
        with self.assertRaisesRegex(RuntimeError, "not valid JSON"):
            self.client.complete("system", f"source: {SOURCE_TEXT}; user", temperature=0.45)

    def test_rejects_non_pinned_cuda_device(self):
        with self.assertRaisesRegex(ValueError, "cuda:0"):
            DictaLMInProcessConfig(device="cuda:1").validate()

    def test_rejects_model_revision_or_template_mismatch(self):
        with self.assertRaisesRegex(ValueError, "revision"):
            DictaLMInProcessClient(
                model=self.model,
                tokenizer=self.tokenizer,
                torch_module=FakeTorch,
                loaded_model_id=PINNED_MODEL_ID,
                loaded_revision="not-the-pinned-revision",
                loaded_precision="float16",
                tokenizer_chat_template_sha256=PINNED_CHAT_TEMPLATE_SHA256,
                source_id=SOURCE_ID,
                source_text=SOURCE_TEXT,
                source_text_sha256=SOURCE_SHA256,
                permission_gate=FakePermissionGate(True),
            )
        with self.assertRaisesRegex(ValueError, "chat-template"):
            DictaLMInProcessClient(
                model=self.model,
                tokenizer=self.tokenizer,
                torch_module=FakeTorch,
                loaded_model_id=PINNED_MODEL_ID,
                loaded_revision=PINNED_MODEL_REVISION,
                loaded_precision="float16",
                tokenizer_chat_template_sha256=hashlib.sha256(b"wrong").hexdigest(),
                source_id=SOURCE_ID,
                source_text=SOURCE_TEXT,
                source_text_sha256=SOURCE_SHA256,
                permission_gate=FakePermissionGate(True),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

# CI trigger: revalidate source-bound authorization fixes on the research branch.
