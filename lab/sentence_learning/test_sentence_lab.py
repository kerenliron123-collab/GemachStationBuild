import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sentence_lab import (
    GENERATION_SYSTEM,
    PROMPT_VERSION,
    OpenAICompatibleClient,
    build_generation_prompt,
    SentenceStore,
    _candidate_rows,
    create_sentence_proposals,
    source_anchor_check,
    source_mark_gate,
    source_letter_sequence_gate,
    source_exact_text_gate,
    normalize_text,
    normalize_source_identity,
    parse_json_object,
    source_fingerprint,
    strict_fidelity_for_domain,
)


class FakeClient:
    model = "fake-hebrew-model"

    def __init__(self):
        self.calls = []

    def complete(self, system, user, temperature=0.2):
        self.calls.append((system, user, temperature))
        if len(self.calls) == 1:
            return json.dumps({
                "candidates": [
                    {"text": "המשפט הראשון נוסח מחדש.", "style": "בהיר"},
                    {"text": "ניסוח חלופי של אותו משפט.", "style": "תמציתי"},
                    {"text": "ניסוח חלופי של אותו משפט.", "style": "כפול"},
                ],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [
                {
                    "index": 0, "meaning_preserved": True,
                    "adds_information": False, "omits_information": False,
                    "changes_key_terms": False, "risk": "low", "notes": "בדיקה לדוגמה"
                },
                {
                    "index": 1, "meaning_preserved": False,
                    "adds_information": True, "omits_information": False,
                    "changes_key_terms": False, "risk": "uncertain", "notes": "חשד לתוספת"
                }
            ]
        }, ensure_ascii=False)


class FakeReviewer:
    model = "separate-review-model"

    def complete(self, system, user, temperature=0.2):
        return json.dumps({
            "reviews": [{
                "index": 0,
                "meaning_preserved": True,
                "adds_information": False,
                "omits_information": False,
                "changes_key_terms": False,
                "risk": "low",
                "notes": "second-model review"
            }]
        }, ensure_ascii=False)



class ExactCopyClient:
    model = "exact-copy-test-model"

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            source = json.loads(user)["source_text_to_rewrite"]
            return json.dumps({
                "candidates": [
                    {"text": source, "style": "exact"},
                    {"text": source[:-1], "style": "truncated"},
                ],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [{
                "index": 0, "meaning_preserved": True,
                "adds_information": False, "omits_information": False,
                "changes_key_terms": False, "risk": "low", "notes": "reviewed"
            }]
        }, ensure_ascii=False)


class MemoryLoopClient:
    model = "memory-loop-generator"

    def __init__(self):
        self.generation_prompts = []
        self.generation_number = 0

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            self.generation_prompts.append(user)
            self.generation_number += 1
            number = self.generation_number
            return json.dumps({
                "candidates": [
                    {"text": f"נוסח מאושר מסבב {number}", "style": "מדוד"},
                    {"text": f"חלופה נוספת מסבב {number}", "style": "נוסף"},
                ],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [
                {
                    "index": index, "meaning_preserved": True,
                    "adds_information": False, "omits_information": False,
                    "changes_key_terms": False, "risk": "low", "notes": "בדיקת מעבדה"
                }
                for index in range(2)
            ]
        }, ensure_ascii=False)


class SameNameReviewer:
    model = "fake-hebrew-model"

    def complete(self, system, user, temperature=0.2):
        return json.dumps({"reviews": []}, ensure_ascii=False)


class SentenceLabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "memory.sqlite3"
        self.store = SentenceStore(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_fingerprint_is_stable_and_separates_source_context(self):
        a = source_fingerprint("שלום, עולם!", "general_hebrew", "Berakhot 2a")
        b = source_fingerprint("שלום עולם", "general_hebrew", "Berakhot 2a")
        c = source_fingerprint("שלום עולם", "general_hebrew", "Berakhot 2b")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_source_fingerprint_keeps_vocalized_and_unvocalized_editions_separate(self):
        pointed = "וַיְהִי־אוֹר"
        unpointed = "ויהי אור"
        self.assertNotEqual(
            source_fingerprint(pointed, "tanakh", "Genesis 1:3"),
            source_fingerprint(unpointed, "tanakh", "Genesis 1:3"),
        )
        with_taamim = "וַיֹּ֥אמֶר אֱלֹהִ֖ים"
        without_taamim = "וַיֹּאמֶר אֱלֹהִים"
        self.assertNotEqual(
            source_fingerprint(with_taamim, "tanakh", "Genesis 1:3"),
            source_fingerprint(without_taamim, "tanakh", "Genesis 1:3"),
        )

    def test_torah_source_fingerprint_keeps_punctuation_and_spacing_separate(self):
        punctuated = source_fingerprint("שלום, עולם!", "tanakh", "Genesis 1:3")
        unpunctuated = source_fingerprint("שלום עולם", "tanakh", "Genesis 1:3")
        differently_spaced = source_fingerprint("שלום,  עולם!", "tanakh", "Genesis 1:3")
        self.assertNotEqual(punctuated, unpunctuated)
        self.assertNotEqual(punctuated, differently_spaced)

        first_id = self.store.get_or_create_source(
            "שלום, עולם!", "tanakh", "Genesis 1:3"
        )
        second_id = self.store.get_or_create_source(
            "שלום עולם", "tanakh", "Genesis 1:3"
        )
        self.assertNotEqual(first_id, second_id)

    def test_source_identity_normalizes_punctuation_but_preserves_marks(self):
        self.assertEqual(
            normalize_source_identity("שלום, עולם!"),
            normalize_source_identity("שלום עולם"),
        )
        self.assertEqual(
            normalize_source_identity("וַיְהִי־אוֹר׃"),
            normalize_source_identity("וַיְהִי אוֹר"),
        )
        self.assertNotEqual(
            normalize_source_identity("וַיְהִי אוֹר"),
            normalize_source_identity("ויהי אור"),
        )

    def test_parse_json_object(self):
        parsed = parse_json_object('{"candidates":[{"text":"נוסח"}]}')
        self.assertEqual(parsed["candidates"][0]["text"], "נוסח")

    def test_candidate_deduplication_and_limit(self):
        rows = _candidate_rows({
            "candidates": [
                "נוסח אחד",
                {"text": "נוסח אחד!", "style": "כפול"},
                {"text": "נוסח שני", "style": "אחר"},
                "נוסח שלישי"
            ]
        }, 2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["text"], "נוסח אחד")
        self.assertEqual(rows[1]["text"], "נוסח שני")

    def test_cannot_rewrite_sentinel_is_not_saved_as_a_candidate(self):
        rows = _candidate_rows({
            "candidates": [
                {"text": "cannot_rewrite", "style": "control"},
                {"text": "נוסח תקין", "style": "candidate"},
            ]
        }, 2)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["text"], "נוסח תקין")

    def test_proposals_are_pending_until_human_approval(self):
        client = FakeClient()
        result = create_sentence_proposals(
            self.store, client, "משפט מקור שהמשתמש סיפק.",
            domain="general_hebrew", source_ref="Test 1a", count=3
        )
        self.assertEqual(result["status"], "proposals_saved_for_human_review")
        self.assertEqual(result["candidate_count"], 2)
        rows = self.store.list_variants("pending")
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row["status"] == "pending" for row in rows))
        self.assertEqual(len(client.calls), 2)
        self.assertIn("human_approval_required", rows[0]["review_json"])

    def test_separate_reviewer_model_is_recorded(self):
        client = FakeClient()
        reviewer = FakeReviewer()
        result = create_sentence_proposals(
            self.store, client, "משפט מקור שהמשתמש סיפק.",
            domain="general_hebrew", count=3, reviewer=reviewer
        )
        self.assertEqual(result["reviewer_model"], "separate-review-model")
        self.assertTrue(result["review_is_separate_model"])
        rows = self.store.list_variants("pending")
        review = json.loads(rows[0]["review_json"])
        self.assertEqual(review["reviewer_model"], "separate-review-model")
        self.assertTrue(review["review_is_separate_model"])

    def test_approved_memory_is_injected_into_the_next_generation_round(self):
        client = MemoryLoopClient()
        source = "משפט מקור קבוע לניסוי המצטבר."
        first = create_sentence_proposals(
            self.store, client, source, domain="general_hebrew",
            source_ref="approved-memory-loop", count=2
        )
        self.assertEqual(first["approved_memory_examples_used"], 0)
        first_rows = {
            row["id"]: row for row in self.store.list_variants("pending")
        }
        approved_text = first_rows[first["saved_ids"][0]]["variant_text"]
        self.store.decide(first["saved_ids"][0], True, "human-reviewer", "נוסח שנבחר")

        second = create_sentence_proposals(
            self.store, client, source, domain="general_hebrew",
            source_ref="approved-memory-loop", count=2
        )
        self.assertEqual(second["approved_memory_examples_used"], 1)
        self.assertIn(approved_text, client.generation_prompts[1])
        self.assertEqual(second["status"], "proposals_saved_for_human_review")

    def test_same_model_name_is_not_recorded_as_a_separate_reviewer(self):
        result = create_sentence_proposals(
            self.store, FakeClient(), "משפט מקור לבדיקת מבקר.",
            domain="general_hebrew", reviewer=SameNameReviewer(), count=2
        )
        self.assertFalse(result["review_is_separate_model"])
        rows = self.store.list_variants("pending")
        review = json.loads(rows[0]["review_json"])
        self.assertFalse(review["review_is_separate_model"])

    def test_approved_variants_are_remembered_as_versions_without_overwrite(self):
        source_id = self.store.get_or_create_source("מקור", "general_hebrew", "Book 1")
        ids = self.store.add_proposals(source_id, [
            {"text": "גרסה ראשונה", "review": {}},
            {"text": "גרסה שנייה", "review": {}},
        ], "test-model")
        self.store.decide(ids[0], True, "reviewer")
        self.store.decide(ids[1], True, "reviewer")
        memory = self.store.approved_memory(source_id)
        self.assertEqual(memory, ["גרסה שנייה", "גרסה ראשונה"])
        rows = self.store.list_variants("approved")
        self.assertEqual([row["version"] for row in rows], [2, 1])

    def test_source_anchor_gate_blocks_approval_when_required_phrase_is_missing(self):
        client = MemoryLoopClient()
        result = create_sentence_proposals(
            self.store, client,
            "משפט מקור קבוע לניסוי המצטבר ובו ביטוי שחייב להישאר.",
            domain="general_hebrew", source_ref="anchor-gate-test", count=2,
            required_terms=["ביטוי שחייב להישאר"],
        )
        rows = {row["id"]: row for row in self.store.list_variants("pending")}
        first = rows[result["saved_ids"][0]]
        review = json.loads(first["review_json"])
        self.assertFalse(review["source_anchor_gate"]["passed"])
        self.assertEqual(
            review["source_anchor_gate"]["missing_required_terms"],
            ["ביטוי שחייב להישאר"],
        )
        with self.assertRaises(ValueError):
            self.store.decide(result["saved_ids"][0], True, "human-reviewer")
        self.store.decide(
            result["saved_ids"][0], True, "human-reviewer",
            "override: נבדק ידנית מול המקור",
        )

    def test_torah_domains_enable_strict_copy_mode_by_default(self):
        for domain in (
            "tanakh", "torah", "neviim", "ketuvim",
            "gemara", "gemara_bavli", "gemara_yerushalmi",
            "rambam", "shulchan_aruch", "Shulchan Aruch",
        ):
            with self.subTest(domain=domain):
                self.assertTrue(strict_fidelity_for_domain(domain))
        self.assertFalse(strict_fidelity_for_domain("general_hebrew"))
        self.assertTrue(strict_fidelity_for_domain("custom_domain", True))

    def test_torah_source_cannot_be_approved_with_override_when_text_changed(self):
        source_text = "נוסח המקור"
        source_id = self.store.get_or_create_source(
            source_text, "tanakh", "Genesis 1:3"
        )
        saved = self.store.add_proposals(
            source_id,
            [{"text": "נוסח ששונה", "review": {}}],
            model_name="fake-hebrew-model",
        )
        with self.assertRaisesRegex(ValueError, "even with an override note"):
            self.store.decide(
                saved[0], True, "human-reviewer",
                "override: נבדק ידנית",
            )
        self.assertEqual(self.store.list_variants("pending")[0]["status"], "pending")

    def test_exact_source_copy_can_be_human_approved_in_torah_domain(self):
        source_text = "וַיְהִי אוֹר׃"
        source_id = self.store.get_or_create_source(
            source_text, "tanakh", "Genesis 1:3"
        )
        saved = self.store.add_proposals(
            source_id,
            [{"text": source_text, "review": {"strict_source_fidelity": True}}],
            model_name="fake-hebrew-model",
        )
        self.store.decide(saved[0], True, "human-reviewer", "העתק מדויק נבדק")
        rows = self.store.list_variants("approved")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["variant_text"], source_text)

    def test_torah_domain_proposals_default_to_strict_source_fidelity(self):
        client = FakeClient()
        result = create_sentence_proposals(
            self.store, client, "טקסט מקור לניסוי", domain="tanakh",
            source_ref="tanakh-default-strict", count=3,
        )
        self.assertEqual(result["status"], "source_preservation_gate_blocked")
        self.assertEqual(result["output_gate"]["mode"], "exact_source_preservation")
        self.assertEqual(result["output_gate"]["blocked_candidate_count"], 2)
        self.assertFalse(result["output_gate"]["auto_approved"])
        self.assertEqual(self.store.list_variants("pending"), [])

    def test_strict_output_gate_keeps_only_exact_copy_and_preserves_whitespace(self):
        source = "וַיְהִי אוֹר׃\n"
        result = create_sentence_proposals(
            self.store, ExactCopyClient(), source,
            domain="tanakh", source_ref="exact-output-gate-test", count=2,
        )
        self.assertEqual(result["status"], "proposals_saved_for_human_review")
        self.assertEqual(result["candidate_count"], 1)
        self.assertEqual(result["output_gate"]["passed_candidate_count"], 1)
        self.assertEqual(result["output_gate"]["blocked_candidate_count"], 1)
        self.assertFalse(result["output_gate"]["auto_approved"])
        rows = self.store.list_variants("pending")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["source_text"], source)
        self.assertEqual(rows[0]["variant_text"], source)
        review = json.loads(rows[0]["review_json"])
        self.assertTrue(review["source_preservation_output_gate"]["passed"])
        self.assertTrue(review["human_approval_required"])

    def test_source_mark_gate_detects_dropped_niqqud_and_taamim(self):
        source = "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י א֑וֹר"
        candidate = "ויאמר אלהים יהי אור"
        result = source_mark_gate(source, candidate)
        self.assertTrue(result["applicable"])
        self.assertFalse(result["passed"])
        self.assertGreater(result["source_marked_letter_count"], 0)
        self.assertEqual(len(result["missing_mark_clusters"]), result["source_marked_letter_count"])

    def test_source_mark_gate_accepts_exact_marked_source_and_ignores_unmarked_text(self):
        source = "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י א֑וֹר׃"
        self.assertTrue(source_mark_gate(source, source)["passed"])
        plain = source_mark_gate("יתגבר כארי לעמוד בבוקר", "יתגבר כארי לעמוד בבוקר")
        self.assertFalse(plain["applicable"])
        self.assertTrue(plain["passed"])

    def test_source_mark_gate_blocks_normal_approval_but_allows_recorded_human_override(self):
        client = MemoryLoopClient()
        source = "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י א֑וֹר"
        result = create_sentence_proposals(
            self.store, client, source,
            domain="general_hebrew", source_ref="marked-source-gate-test", count=2
        )
        rows = {row["id"]: row for row in self.store.list_variants("pending")}
        first = rows[result["saved_ids"][0]]
        review = json.loads(first["review_json"])
        self.assertFalse(review["source_mark_gate"]["passed"])
        with self.assertRaisesRegex(ValueError, "niqqud/ta'amim"):
            self.store.decide(result["saved_ids"][0], True, "human-reviewer")
        self.store.decide(
            result["saved_ids"][0], True, "human-reviewer",
            "override: הושווה ידנית למקור המנוקד והוחלט לשנות את הצורה",
        )

    def test_source_letter_sequence_gate_detects_unanchored_word_omission(self):
        source = "יתגבר כארי לעמוד בבוקר לעבודת בוראו שיהא הוא מעורר השחר"
        candidate = "יתגבר כארי לעמוד בבוקר לעבודת בוראו הוא מעורר השחר"
        result = source_letter_sequence_gate(source, candidate)
        self.assertTrue(result["applicable"])
        self.assertFalse(result["passed"])
        self.assertEqual(
            result["source_letter_count"] - result["candidate_letter_count"],
            len("שיהא"),
        )

    def test_source_letter_sequence_gate_ignores_spacing_punctuation_and_vowels(self):
        source = "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י־אוֹר׃"
        candidate = "ויאמר אלהים יהי אור"
        result = source_letter_sequence_gate(source, candidate)
        self.assertTrue(result["applicable"])
        self.assertTrue(result["passed"])

    def test_strict_source_letter_gate_blocks_approval_after_unanchored_change(self):
        source = "יתגבר כארי לעמוד בבוקר לעבודת בוראו שיהא הוא מעורר השחר"
        candidate = "יתגבר כארי לעמוד בבוקר לעבודת בוראו הוא מעורר השחר"
        source_id = self.store.get_or_create_source(
            source, "shulchan_aruch", "strict-letter-gate-test"
        )
        gate = source_letter_sequence_gate(source, candidate)
        (variant_id,) = self.store.add_proposals(
            source_id,
            [{"text": candidate, "review": {"source_letter_sequence_gate": gate}}],
            "test-model",
        )
        with self.assertRaisesRegex(ValueError, "ordered Hebrew letter sequence"):
            self.store.decide(variant_id, True, "human-reviewer")
        with self.assertRaisesRegex(ValueError, "even with an override note"):
            self.store.decide(
                variant_id, True, "human-reviewer",
                "override: הושווה ידנית למקור והוחלט לאשר שינוי זה",
            )

    def test_hebrew_maqaf_is_a_word_boundary_not_a_diacritic(self):
        self.assertEqual(normalize_text("ויהי־אור׃"), normalize_text("ויהי אור"))
        result = source_anchor_check("וַיְהִי־אוֹר׃", ["ויהי אור"])
        self.assertTrue(result["passed"])
        self.assertEqual(result["missing_required_terms"], [])

    def test_prompt_v2_includes_required_phrases_and_exact_memory_mode(self):
        source = "מאימתי קורין את שמע בערבין."
        required = ["מאימתי קורין את שמע בערבין"]
        payload = json.loads(build_generation_prompt(
            source, "gemara_bavli", "בדיקת נאמנות", [source], 2,
            required_terms=required,
        ))
        self.assertEqual(PROMPT_VERSION, "sentence-lab-v3")
        self.assertEqual(payload["required_source_phrases"], required)
        self.assertTrue(payload["exact_source_preservation_mode"])
        self.assertIn("Return that exact text only", payload["memory_rule"])
        self.assertIn("Do not add a question", payload["source_faithfulness_rule"])
        self.assertIn("אל תהפוך משפט לשאלה חדשה", GENERATION_SYSTEM)

    def test_prompt_v2_without_exact_memory_still_requires_anchors(self):
        payload = json.loads(build_generation_prompt(
            "מאימתי קורין את שמע בערבין.",
            "gemara_bavli", "בדיקת נאמנות", [], 2,
            required_terms=["מאימתי קורין את שמע בערבין"],
        ))
        self.assertFalse(payload["exact_source_preservation_mode"])
        self.assertEqual(
            payload["required_source_phrases"],
            ["מאימתי קורין את שמע בערבין"],
        )

    def test_strict_source_fidelity_mode_requires_exact_copy_or_abstention(self):
        source = "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י א֑וֹר"
        payload = json.loads(build_generation_prompt(
            source, "tanakh", "strict trial", [], 2,
            strict_source_fidelity=True,
        ))
        self.assertTrue(payload["strict_source_fidelity_mode"])
        self.assertIn("Return source_text_to_rewrite exactly", payload["strict_source_fidelity_rule"])
        self.assertIn("אין לשכתב כלל", GENERATION_SYSTEM)

    def test_strict_source_fidelity_reports_gate_failures_and_blocks_output(self):
        client = FakeClient()
        result = create_sentence_proposals(
            self.store, client, "יתגבר כארי לעמוד בבוקר",
            domain="shulchan_aruch", source_ref="strict-report-test",
            count=2, strict_source_fidelity=True,
        )
        self.assertEqual(result["status"], "source_preservation_gate_blocked")
        self.assertEqual(result["output_gate"]["blocked_candidate_count"], 2)
        self.assertIn(
            "letters_or_terms_changed",
            result["blocked_candidates"][0]["failure_reasons"],
        )
        self.assertEqual(self.store.list_variants("pending"), [])

    def test_exact_text_gate_detects_punctuation_and_spacing_changes(self):
        source = "יתגבר כארי, לעמוד בבוקר."
        candidate = "יתגבר כארי לעמוד בבוקר"
        letter_gate = source_letter_sequence_gate(source, candidate)
        exact_gate = source_exact_text_gate(source, candidate)
        self.assertTrue(letter_gate["passed"])
        self.assertFalse(exact_gate["passed"])
        self.assertNotEqual(exact_gate["first_mismatch_index"], None)

    def test_strict_exact_text_gate_blocks_approval_without_override(self):
        source = "יתגבר כארי, לעמוד בבוקר."
        candidate = "יתגבר כארי לעמוד בבוקר"
        source_id = self.store.get_or_create_source(
            source, "shulchan_aruch", "strict-exact-text-gate-test"
        )
        exact_gate = source_exact_text_gate(source, candidate)
        (variant_id,) = self.store.add_proposals(
            source_id,
            [{"text": candidate, "review": {"source_exact_text_gate": exact_gate}}],
            "test-model",
        )
        with self.assertRaisesRegex(ValueError, "not an exact copy"):
            self.store.decide(variant_id, True, "human-reviewer")

    def test_source_anchor_gate_accepts_required_phrase(self):
        result = source_anchor_check(
            "זהו ביטוי שחייב להישאר בתוך הנוסח.",
            ["ביטוי שחייב להישאר"],
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["missing_required_terms"], [])

    def test_rejected_variant_never_enters_approved_export(self):
        source_id = self.store.get_or_create_source("מקור", "general_hebrew")
        ids = self.store.add_proposals(source_id, [
            {"text": "נוסח מאושר", "review": {}},
            {"text": "נוסח נדחה", "review": {}},
        ], "test-model")
        self.store.decide(ids[0], True, "reviewer")
        self.store.decide(ids[1], False, "reviewer", "לא שומר על המשמעות")
        output = Path(self.temp.name) / "approved.jsonl"
        count = self.store.export_approved(output)
        rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(count, 1)
        self.assertEqual(rows[0]["variant_text"], "נוסח מאושר")

    def test_only_pending_variants_can_be_decided_once(self):
        source_id = self.store.get_or_create_source("מקור", "general")
        (variant_id,) = self.store.add_proposals(source_id, [{"text": "נוסח", "review": {}}], "model")
        self.store.decide(variant_id, True, "reviewer")
        with self.assertRaises(ValueError):
            self.store.decide(variant_id, False, "reviewer")

    def test_human_identifier_is_mandatory(self):
        source_id = self.store.get_or_create_source("מקור", "general")
        (variant_id,) = self.store.add_proposals(source_id, [{"text": "נוסח", "review": {}}], "model")
        with self.assertRaises(ValueError):
            self.store.decide(variant_id, True, " ")

    def test_remote_endpoint_requires_explicit_opt_in(self):
        with self.assertRaises(ValueError):
            OpenAICompatibleClient("https://example.com/v1/chat/completions")
        client = OpenAICompatibleClient(
            "https://example.com/v1/chat/completions", allow_remote=True
        )
        self.assertEqual(client.endpoint, "https://example.com/v1/chat/completions")



class OpenAICompatibleClientMetadataTests(unittest.TestCase):
    class FakeResponse:
        def __init__(self, payload):
            self.payload = payload

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def read(self):
            return json.dumps(self.payload, ensure_ascii=False).encode("utf-8")

    def test_completion_metadata_preserves_finish_reason_usage_and_legacy_text_api(self):
        content = json.dumps({"candidates": [], "cannot_rewrite": True}, ensure_ascii=False)
        payload = {
            "id": "chatcmpl-test-metadata",
            "model": "dictalm-test-revision",
            "choices": [{
                "message": {"role": "assistant", "content": content},
                "finish_reason": "length",
            }],
            "usage": {
                "prompt_tokens": 321,
                "completion_tokens": 1800,
                "total_tokens": 2121,
            },
        }
        client = OpenAICompatibleClient(
            "http://127.0.0.1:8080/v1/chat/completions",
            model="dictalm-test-revision",
        )
        with patch(
            "sentence_lab.urllib.request.urlopen",
            side_effect=[
                self.FakeResponse(payload),
                self.FakeResponse(payload),
            ],
        ):
            result = client.complete_with_metadata("system", "user", temperature=0.45)
            legacy_content = client.complete("system", "user", temperature=0.45)

        self.assertEqual(result["content"], content)
        self.assertEqual(result["metadata"]["finish_reason"], "length")
        self.assertEqual(result["metadata"]["prompt_tokens"], 321)
        self.assertEqual(result["metadata"]["completion_tokens"], 1800)
        self.assertEqual(result["metadata"]["total_tokens"], 2121)
        self.assertEqual(result["metadata"]["requested_max_tokens"], 1800)
        self.assertEqual(result["metadata"]["response_character_count"], len(content))
        self.assertEqual(result["metadata"]["response_id"], "chatcmpl-test-metadata")
        self.assertEqual(result["metadata"]["response_model"], "dictalm-test-revision")
        self.assertEqual(legacy_content, content)

if __name__ == "__main__":
    unittest.main(verbosity=2)
