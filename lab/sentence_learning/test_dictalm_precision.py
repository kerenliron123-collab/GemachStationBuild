import unittest

from dictalm_precision import supports_native_bf16


class DictaLMPrecisionPolicyTests(unittest.TestCase):
    def test_t4_turing_uses_fp16_not_emulated_bf16(self):
        self.assertFalse(supports_native_bf16((7, 5)))

    def test_ampere_and_newer_support_native_bf16(self):
        self.assertTrue(supports_native_bf16((8, 0)))
        self.assertTrue(supports_native_bf16((8, 6)))
        self.assertTrue(supports_native_bf16((9, 0)))

    def test_invalid_compute_capability_is_rejected(self):
        for value in ("7.5", (7,), (-1, 0), (8, -1), (True, 0)):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    supports_native_bf16(value)


if __name__ == "__main__":
    unittest.main()
