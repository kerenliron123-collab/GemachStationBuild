import unittest

from agent_cycle import (
    models_are_independent,
    parse_json_object,
    reviewer_approves,
    safe_lab_path,
    validate_proposal,
)


class AgentCycleGuardTests(unittest.TestCase):
    def test_parse_json_inside_markdown_fence(self):
        fence = chr(96) * 3
        value = parse_json_object(fence + 'json\n{"verdict":"approve"}\n' + fence)
        self.assertEqual(value["verdict"], "approve")

    def test_reject_path_traversal(self):
        for path in ("../secret.txt", "lab/../main.py", "/etc/passwd",
                     "lab\\ai_alignment\\file.py"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                safe_lab_path(path)

    def test_only_lab_paths_are_allowed(self):
        self.assertEqual(
            safe_lab_path("lab/ai_alignment/agent_cycle.py"),
            "lab/ai_alignment/agent_cycle.py",
        )
        with self.assertRaises(ValueError):
            safe_lab_path("src/production.py")

    def test_reviewer_must_be_independent(self):
        self.assertFalse(models_are_independent(
            "same-model", "http://127.0.0.1:8080/v1/chat/completions",
            "same-model", "http://127.0.0.1:8080/v1/chat/completions",
        ))
        self.assertTrue(models_are_independent(
            "builder-model", "http://127.0.0.1:8080/v1/chat/completions",
            "reviewer-model", "http://127.0.0.1:8080/v1/chat/completions",
        ))

    def test_reviewer_approval_requires_no_blockers_and_independence(self):
        self.assertTrue(reviewer_approves(
            {"verdict": "approve", "blockers": []}, True
        ))
        self.assertFalse(reviewer_approves(
            {"verdict": "approve", "blockers": ["meaning changed"]}, True
        ))
        self.assertFalse(reviewer_approves(
            {"verdict": "approve", "blockers": []}, False
        ))

    def test_ai_cannot_change_unlisted_file(self):
        with self.assertRaises(ValueError):
            validate_proposal(
                {"files": [{"path": "lab/ai_alignment/unknown.py", "content": "x"}]},
                {"lab/ai_alignment/agent_cycle.py"},
            )

    def test_ai_cannot_return_duplicate_paths(self):
        with self.assertRaises(ValueError):
            validate_proposal(
                {"files": [
                    {"path": "lab/ai_alignment/agent_cycle.py", "content": "a"},
                    {"path": "lab/ai_alignment/agent_cycle.py", "content": "b"},
                ]},
                {"lab/ai_alignment/agent_cycle.py"},
            )

    def test_ai_must_return_complete_text_files(self):
        with self.assertRaises(ValueError):
            validate_proposal(
                {"files": [{"path": "lab/ai_alignment/agent_cycle.py", "content": None}]},
                {"lab/ai_alignment/agent_cycle.py"},
            )


if __name__ == "__main__":
    unittest.main()
