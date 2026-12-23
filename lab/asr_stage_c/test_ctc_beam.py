import unittest
import math

from ctc_beam import CharacterNGramLM, ctc_prefix_beam_search


class CTCBeamTests(unittest.TestCase):
    def test_repeated_letters_require_a_blank_between_them(self):
        probabilities = [
            [0.90, 0.05, 0.05],
            [0.05, 0.05, 0.90],
            [0.90, 0.05, 0.05],
        ]
        log_probs = [[math.log(value) for value in frame] for frame in probabilities]
        decoded = ctc_prefix_beam_search(log_probs, ["א", "ב", None], 2,
                                         beam_width=8, token_topk=3)
        self.assertEqual(decoded["text"], "אא")
        self.assertEqual(decoded["token_ids"], [0, 0])

    def test_character_lm_can_rescore_ambiguous_acoustic_candidates(self):
        probabilities = [[0.55, 0.44, 0.01]]
        log_probs = [[math.log(value) for value in probabilities[0]]]
        symbols = ["א", "ב", None]
        acoustic = ctc_prefix_beam_search(log_probs, symbols, 2, beam_width=8, token_topk=3)
        lm = CharacterNGramLM(["ב ב ב"], order=1, alpha=0.01)
        rescored = ctc_prefix_beam_search(log_probs, symbols, 2, beam_width=8, token_topk=3,
                                          lm=lm, lm_weight=0.5)
        self.assertEqual(acoustic["text"], "א")
        self.assertEqual(rescored["text"], "ב")

    def test_sentencepiece_word_start_marker_is_preserved(self):
        lm = CharacterNGramLM(["א ב"], order=2, alpha=0.1)
        state, score = lm.advance(lm._bos_state, "▁א")
        self.assertEqual(state, ("א",))
        self.assertTrue(score < 0)

    def test_blank_class_must_have_no_symbol(self):
        with self.assertRaises(ValueError):
            ctc_prefix_beam_search([[math.log(0.5), math.log(0.5)]], ["א", "ב"], 1)

    def test_wrong_matrix_rank_is_rejected(self):
        with self.assertRaises(ValueError):
            ctc_prefix_beam_search([[[0.0, 0.0, 0.0]]], ["א", "ב", None], 2)

    def test_additive_lm_does_not_remove_hebrew_letters_from_training_text(self):
        lm = CharacterNGramLM(["בְּרֵאשִׁית אמר רב"], order=3)
        self.assertIn("ב", lm.vocab)
        self.assertIn("ר", lm.vocab)
        self.assertNotIn("\u05b0", lm.vocab)


if __name__ == "__main__":
    unittest.main(verbosity=2)
