import unittest

from select_gimmel_margin import select_margin


def make_report(base_wer, base_cer, variants, **extra):
    return {
        "status": "gimmel_postprocessing_evaluation_complete",
        "base_raw": {"wer": base_wer, "cer_no_spaces": base_cer},
        "test_samples": 72,
        "test_recording_groups": 43,
        "gimmel_sum_by_score_margin": variants,
        **extra,
    }


class GimmelValidationGateTests(unittest.TestCase):
    def test_selects_best_variant_only_when_both_metrics_do_not_regress(self):
        report = make_report(0.80, 0.30, {
            "1.0": {"wer": 0.78, "cer_no_spaces": 0.31, "changed_word_occurrences": 300},
            "2.0": {"wer": 0.79, "cer_no_spaces": 0.29, "changed_word_occurrences": 250},
            "4.0": {"wer": 0.81, "cer_no_spaces": 0.28, "changed_word_occurrences": 100},
            "6.0": {"wer": 0.79, "cer_no_spaces": 0.30, "changed_word_occurrences": 200},
        })
        selected = select_margin(report)
        self.assertTrue(selected["gimmel_enabled"])
        self.assertEqual(selected["selected_margin"], 2.0)
        self.assertAlmostEqual(selected["validation_delta_wer"], -0.01)
        self.assertAlmostEqual(selected["validation_delta_cer"], -0.01)
        self.assertFalse(selected["deployment_approved"])
        self.assertEqual(
            [r["margin"] for r in selected["rejected_variants"]],
            [1.0, 4.0],
        )

    def test_disables_gimmel_when_every_variant_regresses_one_metric(self):
        # Mirrors the actual Stage-C validation result: margin 4 improves WER
        # slightly but worsens CER; no setting qualifies for automatic correction.
        report = make_report(0.50625, 0.195914, {
            "0.0": {"wer": 0.628125, "cer_no_spaces": 0.257814, "changed_word_occurrences": 631},
            "0.25": {"wer": 0.6075, "cer_no_spaces": 0.252173, "changed_word_occurrences": 587},
            "0.5": {"wer": 0.598125, "cer_no_spaces": 0.248971, "changed_word_occurrences": 561},
            "1.0": {"wer": 0.568125, "cer_no_spaces": 0.239823, "changed_word_occurrences": 488},
            "2.0": {"wer": 0.53625, "cer_no_spaces": 0.227626, "changed_word_occurrences": 387},
            "4.0": {"wer": 0.5025, "cer_no_spaces": 0.209026, "changed_word_occurrences": 209},
        })
        selected = select_margin(report)
        self.assertFalse(selected["gimmel_enabled"])
        self.assertIsNone(selected["selected_margin"])
        self.assertEqual(selected["validation_selected_wer"], 0.50625)
        self.assertEqual(selected["validation_selected_cer"], 0.195914)
        self.assertEqual(selected["validation_delta_wer"], 0.0)
        self.assertEqual(selected["validation_delta_cer"], 0.0)
        self.assertEqual(selected["changed_word_occurrences"], 0)
        self.assertIn("preserve the original CTC output", selected["note"])

    def test_ignores_any_test_metrics_and_selects_from_validation_only(self):
        report = make_report(0.80, 0.30, {
            "1.0": {"wer": 0.79, "cer_no_spaces": 0.29, "changed_word_occurrences": 30},
            "2.0": {"wer": 0.78, "cer_no_spaces": 0.29, "changed_word_occurrences": 40},
        }, test_wer=0.0, test_cer=0.0)
        self.assertEqual(select_margin(report)["selected_margin"], 2.0)

    def test_prefers_fewer_edits_after_wer_and_cer_tie(self):
        report = make_report(0.80, 0.30, {
            "1.0": {"wer": 0.79, "cer_no_spaces": 0.29, "changed_word_occurrences": 100},
            "2.0": {"wer": 0.79, "cer_no_spaces": 0.29, "changed_word_occurrences": 50},
            "3.0": {"wer": 0.79, "cer_no_spaces": 0.29, "changed_word_occurrences": 50},
        })
        self.assertEqual(select_margin(report)["selected_margin"], 3.0)

    def test_rejects_invalid_metrics(self):
        report = make_report(float("nan"), 0.30, {
            "1.0": {"wer": 0.79, "cer_no_spaces": 0.29, "changed_word_occurrences": 3},
        })
        with self.assertRaises(ValueError):
            select_margin(report)


if __name__ == "__main__":
    unittest.main(verbosity=2)
