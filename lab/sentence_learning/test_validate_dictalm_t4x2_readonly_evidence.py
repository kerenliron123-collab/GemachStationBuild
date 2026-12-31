import copy
import unittest

from validate_dictalm_t4x2_readonly_evidence import (
    EXPECTED_PACKAGES,
    EXPECTED_PARAMETER_COUNT,
    MODEL_ID,
    MODEL_REVISION,
    CHAT_TEMPLATE_SHA256,
    REQUIRED_FALSE_GUARDS,
    validate_report,
)


def valid_report():
    devices = []
    for index in range(2):
        devices.append({
            "index": index,
            "name": "Tesla T4",
            "compute_capability": [7, 5],
            "free_vram_before_load_bytes": 15_526_068_224,
            "free_vram_after_load_bytes": 12_074_156_032,
            "peak_allocated_bytes": 3_441_689_600,
            "parameter_count": EXPECTED_PARAMETER_COUNT,
            "parameter_dtypes": {"torch.float16": EXPECTED_PARAMETER_COUNT},
            "load_dtype": "torch.float16",
            "bf16_native_supported": False,
            "loaded_revision": MODEL_REVISION,
            "checkpoint_keys_all_loaded": True,
            "loading_info_issue_counts": {
                "missing_keys": 0,
                "unexpected_keys": 0,
                "mismatched_keys": 0,
                "error_msgs": 0,
            },
            "base_model_frozen": True,
            "all_parameters_on_target_gpu": True,
            "load_only": True,
        })
    return {
        "schema_version": "dictalm-t4x2-readonly-load-smoke-v1",
        "status": "passed",
        "checked_at_utc": "2026-12-30T20:21:40.126809+00:00",
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "model_type": "qwen3",
        "architectures": ["Qwen3ForCausalLM"],
        "chat_template_sha256": CHAT_TEMPLATE_SHA256,
        "torch_cuda_build": "13.0",
        "packages": copy.deepcopy(EXPECTED_PACKAGES),
        "repository_commit": "a95036c63b8c9b3ac5b99589231a515512184c47",
        "device_count": 2,
        "devices": devices,
        "required_free_vram_gb_per_gpu": 8,
        "required_free_disk_gb": 8,
        "free_disk_bytes_before_model_download": 2_683_751_518_208,
        "read_only_guards": {name: False for name in REQUIRED_FALSE_GUARDS},
    }


class ReadOnlyLoadEvidenceTests(unittest.TestCase):
    def test_valid_two_gpu_read_only_report_passes(self):
        result = validate_report(valid_report())
        self.assertEqual(result["status"], "PASS_READ_ONLY_EVIDENCE_VALIDATION")
        self.assertFalse(result["training_started"])
        self.assertFalse(result["model_weights_changed"])
        self.assertEqual(len(result["devices"]), 2)

    def test_missing_gpu_is_rejected(self):
        report = valid_report()
        report["devices"].pop()
        report["device_count"] = 1
        with self.assertRaisesRegex(ValueError, "exactly two"):
            validate_report(report)

    def test_checkpoint_key_mismatch_is_rejected(self):
        report = valid_report()
        report["devices"][0]["loading_info_issue_counts"]["missing_keys"] = 1
        with self.assertRaisesRegex(ValueError, "loader reported"):
            validate_report(report)

    def test_training_guard_must_remain_false(self):
        report = valid_report()
        report["read_only_guards"]["trainer_train_called"] = True
        with self.assertRaisesRegex(ValueError, "trainer_train_called"):
            validate_report(report)

    def test_model_revision_mismatch_is_rejected(self):
        report = valid_report()
        report["devices"][1]["loaded_revision"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "pinned revision"):
            validate_report(report)

    def test_bf16_is_rejected_on_t4(self):
        report = valid_report()
        report["devices"][0]["bf16_native_supported"] = True
        with self.assertRaisesRegex(ValueError, "native BF16"):
            validate_report(report)

    def test_package_version_drift_is_rejected(self):
        report = valid_report()
        report["packages"]["trl"] = "0.0.0"
        with self.assertRaisesRegex(ValueError, "package versions"):
            validate_report(report)

    def test_timezone_missing_is_rejected(self):
        report = valid_report()
        report["checked_at_utc"] = "2026-12-30T20:21:40"
        with self.assertRaisesRegex(ValueError, "timezone"):
            validate_report(report)

    def test_low_vram_is_rejected(self):
        report = valid_report()
        report["devices"][1]["free_vram_after_load_bytes"] = 1
        with self.assertRaisesRegex(ValueError, "minimum free VRAM after"):
            validate_report(report)


if __name__ == "__main__":
    unittest.main(verbosity=2)
