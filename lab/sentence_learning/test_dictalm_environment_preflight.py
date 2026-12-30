import json
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import dictalm_environment_preflight as environment_preflight
from dictalm_environment_preflight import (
    _probe_nvidia_smi,
    _probe_windows_system,
    inspect_model_artifacts,
    run_environment_preflight,
)


GIB = 1024 ** 3


def fake_torch(cuda_available=True, free_gib=12, total_gib=16):
    properties = SimpleNamespace(
        name="Test GPU", total_memory=total_gib * GIB, major=8, minor=9
    )
    cuda = SimpleNamespace(
        is_available=lambda: cuda_available,
        device_count=lambda: 1 if cuda_available else 0,
        current_device=lambda: 0,
        get_device_properties=lambda index: properties,
        mem_get_info=lambda index: (free_gib * GIB, total_gib * GIB),
        is_bf16_supported=lambda: True,
    )
    return SimpleNamespace(
        __version__="2.test",
        version=SimpleNamespace(cuda="test-cuda"),
        cuda=cuda,
    )


def complete_libraries():
    return {
        "versions": {name: "test" for name in (
            "torch", "transformers", "datasets", "peft", "trl",
            "accelerate", "safetensors", "huggingface-hub",
        )},
        "missing_or_incompatible": [],
        "api_contract": {"checked": True, "issues": []},
    }


class DictaLMEnvironmentPreflightTests(unittest.TestCase):
    def test_python_310_is_rejected_by_runtime_preflight(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(environment_preflight.sys, "version_info", (3, 10, 18)), \
                 patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()):
                report = run_environment_preflight(
                    temp,
                    require_cuda=True,
                    model_revision="a" * 40,
                    require_model_revision=True,
                )
        self.assertIn("python_3_11_or_newer_required", report["errors"])
        self.assertFalse(report["ready_for_training"])
        self.assertFalse(report["training_started"])
        self.assertFalse(report["model_weights_changed"])

    def test_nvidia_smi_probe_parses_realistic_csv_output(self):
        output = "0, NVIDIA RTX Test, 560.94, 16384, 12288, 8.9\n"
        completed = SimpleNamespace(returncode=0, stdout=output, stderr="")
        with patch("dictalm_environment_preflight.shutil.which", return_value="nvidia-smi"), \
             patch("dictalm_environment_preflight.subprocess.run", return_value=completed) as run:
            report = _probe_nvidia_smi()
        self.assertTrue(report["available"])
        self.assertEqual(report["device_count"], 1)
        self.assertEqual(report["devices"][0]["name"], "NVIDIA RTX Test")
        self.assertEqual(report["devices"][0]["driver_version"], "560.94")
        self.assertEqual(report["devices"][0]["total_vram_bytes"], 16384 * 1024 * 1024)
        self.assertEqual(report["devices"][0]["free_vram_bytes"], 12288 * 1024 * 1024)
        self.assertEqual(report["devices"][0]["compute_capability"], "8.9")
        self.assertTrue(run.call_args.kwargs["timeout"] <= 15)

    def test_windows_system_probe_reports_intel_graphics_cpu_and_ram(self):
        payload = {
            "cpu_name": "Intel Core i5-6300U",
            "total_ram_bytes": 8 * GIB,
            "video_controllers": [{
                "Name": "Intel HD Graphics 520",
                "VideoProcessor": "Intel HD Graphics Family",
                "AdapterRAM": 1024 * 1024 * 1024,
                "DriverVersion": "20.19.15.5126",
                "PNPDeviceID": "PCI\\\\VEN_8086",
            }],
        }
        completed = SimpleNamespace(
            returncode=0, stdout=json.dumps(payload), stderr=""
        )
        with patch.object(environment_preflight.sys, "platform", "win32"), \
             patch("dictalm_environment_preflight.shutil.which", return_value="powershell.exe"), \
             patch("dictalm_environment_preflight.subprocess.run", return_value=completed):
            report = _probe_windows_system()
        self.assertTrue(report["available"])
        self.assertEqual(report["cpu_name"], "Intel Core i5-6300U")
        self.assertEqual(report["total_ram_bytes"], 8 * GIB)
        self.assertEqual(report["video_controllers"][0]["name"], "Intel HD Graphics 520")

    def test_hardware_only_mode_recognizes_intel_but_rejects_cuda_training(self):
        system = {
            "available": True,
            "cpu_name": "Intel Core i5-6300U",
            "total_ram_bytes": 8 * GIB,
            "video_controllers": [{
                "name": "Intel HD Graphics 520",
                "video_processor": "Intel HD Graphics Family",
                "adapter_ram_bytes": None,
                "driver_version": "20.19.15.5126",
                "pnp_device_id": "PCI\\\\VEN_8086",
            }],
        }
        nvidia = {"available": False, "error": "nvidia-smi_not_found", "devices": []}
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(environment_preflight, "_probe_windows_system", return_value=system), \
                 patch.object(environment_preflight, "_probe_nvidia_smi", return_value=nvidia), \
                 patch("dictalm_environment_preflight.importlib.import_module", side_effect=ImportError("torch missing")):
                report = run_environment_preflight(temp, hardware_only=True, min_free_vram_gb=8)
        self.assertTrue(report["hardware_detected"])
        self.assertFalse(report["cuda_device_detected"])
        self.assertFalse(report["hardware_probe_passed"])
        self.assertFalse(report["ready_for_training"])
        self.assertIn(
            "no_cuda_capable_gpu_detected_intel_or_other_integrated_graphics_cannot_run_this_lora_trainer",
            report["errors"],
        )
        self.assertEqual(report["gpu"]["windows_system"]["video_controllers"][0]["name"], "Intel HD Graphics 520")

    def test_hardware_only_mode_works_without_torch_or_training_packages(self):
        nvidia = {
            "available": True,
            "device_count": 1,
            "devices": [{
                "index": 0,
                "name": "NVIDIA RTX Test",
                "driver_version": "560.94",
                "total_vram_bytes": 16 * GIB,
                "free_vram_bytes": 10 * GIB,
                "compute_capability": "8.9",
            }],
        }
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(environment_preflight, "_probe_nvidia_smi", return_value=nvidia), \
                 patch("dictalm_environment_preflight.importlib.import_module", side_effect=ImportError("torch missing")), \
                 patch.object(environment_preflight, "_library_contract") as library_check:
                report = run_environment_preflight(temp, hardware_only=True, min_free_vram_gb=8)
            library_check.assert_not_called()
        self.assertTrue(report["hardware_detected"])
        self.assertTrue(report["hardware_probe_passed"])
        self.assertFalse(report["ready_for_training"])
        self.assertFalse(report["training_started"])
        self.assertFalse(report["model_weights_changed"])
        self.assertEqual(report["gpu"]["nvidia_smi"]["devices"][0]["name"], "NVIDIA RTX Test")

    def test_hardware_only_mode_rejects_insufficient_nvidia_free_vram(self):
        nvidia = {
            "available": True,
            "device_count": 1,
            "devices": [{
                "index": 0, "name": "NVIDIA RTX Test", "driver_version": "560.94",
                "total_vram_bytes": 16 * GIB, "free_vram_bytes": 4 * GIB,
                "compute_capability": "8.9",
            }],
        }
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(environment_preflight, "_probe_nvidia_smi", return_value=nvidia), \
                 patch("dictalm_environment_preflight.importlib.import_module", side_effect=ImportError("torch missing")):
                report = run_environment_preflight(temp, hardware_only=True, min_free_vram_gb=8)
        self.assertTrue(report["hardware_detected"])
        self.assertFalse(report["hardware_probe_passed"])
        self.assertFalse(report["ready_for_training"])
        self.assertTrue(any("GiB_free_vram" in error for error in report["errors"]))

    def test_reports_gpu_and_pinned_model_revision_without_loading_weights(self):
        revision = "a" * 40
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()):
                report = run_environment_preflight(
                    temp, require_cuda=True, model_revision=revision, require_model_revision=True
                )

            self.assertTrue(report["ready_for_training"])
            self.assertEqual(report["model_revision"], revision)
            self.assertEqual(report["gpu"]["device"], "Test GPU")
            self.assertEqual(report["gpu"]["free_vram_bytes"], 12 * GIB)
            self.assertFalse(report["training_started"])
            self.assertFalse(report["model_weights_changed"])
            saved = json.loads((Path(temp) / "environment-preflight.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["schema_version"], "dictalm-environment-preflight-v1")
            self.assertFalse(saved["training_started"])
            self.assertFalse(saved["model_weights_changed"])

    def test_model_artifact_probe_uses_exact_revision_without_loading_weights(self):
        revision = "2" * 40
        config = SimpleNamespace(
            _commit_hash=revision,
            is_encoder_decoder=False,
            architectures=["TestForCausalLM"],
            model_type="test-causal-lm",
            max_position_embeddings=4096,
            vocab_size=32000,
        )

        class FakeTokenizer:
            chat_template = "{{ messages }}"
            def __len__(self):
                return 32000

        config_loader = SimpleNamespace(from_pretrained=Mock(return_value=config))
        tokenizer_loader = SimpleNamespace(from_pretrained=Mock(return_value=FakeTokenizer()))
        fake_transformers = types.ModuleType("transformers")
        fake_transformers.AutoConfig = config_loader
        fake_transformers.AutoTokenizer = tokenizer_loader

        with patch.dict("sys.modules", {"transformers": fake_transformers}):
            result = inspect_model_artifacts("dicta-il/test-model", revision)

        config_loader.from_pretrained.assert_called_once_with(
            "dicta-il/test-model", revision=revision, trust_remote_code=False
        )
        tokenizer_loader.from_pretrained.assert_called_once_with(
            "dicta-il/test-model", revision=revision, trust_remote_code=False
        )
        self.assertEqual(result["config_revision"], revision)
        self.assertTrue(result["chat_template_present"])
        self.assertFalse(result["weight_tensors_downloaded"])

    def test_model_artifact_probe_rejects_missing_chat_template(self):
        revision = "3" * 40
        config = SimpleNamespace(
            _commit_hash=revision,
            is_encoder_decoder=False,
            architectures=["TestForCausalLM"],
            model_type="test-causal-lm",
            max_position_embeddings=4096,
            vocab_size=32000,
        )
        fake_transformers = types.ModuleType("transformers")
        fake_transformers.AutoConfig = SimpleNamespace(from_pretrained=lambda *args, **kwargs: config)
        fake_transformers.AutoTokenizer = SimpleNamespace(
            from_pretrained=lambda *args, **kwargs: SimpleNamespace(chat_template=None)
        )
        with patch.dict("sys.modules", {"transformers": fake_transformers}):
            with self.assertRaisesRegex(RuntimeError, "no chat template"):
                inspect_model_artifacts("dicta-il/test-model", revision)

    def test_inspects_pinned_model_config_and_tokenizer_without_weights(self):
        metadata = {
            "revision": "f" * 40,
            "model_type": "test-causal-lm",
            "chat_template_present": True,
            "weight_tensors_downloaded": False,
        }
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()), \
                 patch.object(environment_preflight, "inspect_model_artifacts", return_value=metadata) as inspect:
                report = run_environment_preflight(
                    temp, require_cuda=True, model_revision="f" * 40,
                    require_model_revision=True, inspect_model=True
                )
            inspect.assert_called_once()
            self.assertTrue(report["ready_for_training"])
            self.assertFalse(report["model_metadata"]["weight_tensors_downloaded"])

    def test_model_metadata_failure_blocks_training_readiness(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()), \
                 patch.object(environment_preflight, "inspect_model_artifacts", side_effect=RuntimeError("no chat template")):
                report = run_environment_preflight(
                    temp, require_cuda=True, model_revision="1" * 40,
                    require_model_revision=True, inspect_model=True
                )
            self.assertFalse(report["ready_for_training"])
            self.assertTrue(any(error.startswith("model_metadata_inspection_failed:") for error in report["errors"]))

    def test_blocks_when_free_vram_is_below_requested_minimum(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch(free_gib=4)):
                report = run_environment_preflight(
                    temp, min_free_vram_gb=8, require_cuda=True, model_revision="b" * 40
                )
            self.assertFalse(report["ready_for_training"])
            self.assertTrue(any(error.startswith("insufficient_free_vram:") for error in report["errors"]))

    def test_blocks_when_cuda_is_required_but_not_available(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch(cuda_available=False)):
                report = run_environment_preflight(
                    temp, require_cuda=True, model_revision="c" * 40
                )
            self.assertFalse(report["ready_for_training"])
            self.assertIn("cuda_gpu_required_but_unavailable", report["errors"])

    def test_blocks_invalid_or_missing_model_revision_when_required(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()):
                report = run_environment_preflight(
                    temp, require_cuda=True, model_revision="not-a-commit"
                )
            self.assertFalse(report["ready_for_training"])
            self.assertIn("model_revision_must_be_a_40_character_commit_SHA", report["errors"])

    def test_blocks_missing_dependencies_and_records_versions(self):
        with tempfile.TemporaryDirectory() as temp:
            libraries = complete_libraries()
            libraries["missing_or_incompatible"] = ["missing_python_package:trl"]
            with patch("dictalm_environment_preflight._library_contract", return_value=libraries), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()):
                report = run_environment_preflight(
                    temp, require_cuda=True, model_revision="d" * 40
                )
            self.assertFalse(report["ready_for_training"])
            self.assertIn("missing_python_package:trl", report["errors"])
            self.assertIn("torch", report["libraries"]["versions"])

    def test_model_revision_resolution_is_pinned_before_training(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("dictalm_environment_preflight._library_contract", return_value=complete_libraries()), \
                 patch("dictalm_environment_preflight.importlib.import_module", return_value=fake_torch()), \
                 patch.object(environment_preflight, "resolve_model_revision", return_value="e" * 40):
                report = run_environment_preflight(
                    temp, require_cuda=True, resolve_latest_model=True, require_model_revision=True
                )
            self.assertTrue(report["ready_for_training"])
            self.assertEqual(report["model_revision"], "e" * 40)
            self.assertTrue(report["model_revision_pinned"])

    def test_rejects_non_positive_vram_threshold(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "greater than zero"):
                run_environment_preflight(temp, min_free_vram_gb=0)


    def test_sft_config_contract_uses_fractional_warmup_steps(self):
        self.assertIn("warmup_steps", environment_preflight.SFT_CONFIG_REQUIRED)
        self.assertNotIn("warmup_ratio", environment_preflight.SFT_CONFIG_REQUIRED)


if __name__ == "__main__":
    unittest.main(verbosity=2)
