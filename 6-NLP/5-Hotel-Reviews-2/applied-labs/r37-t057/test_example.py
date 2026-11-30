"""Unit and regression tests for the token-budget preflight worked example."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout

import example


class TestTokenBudgetPreflight(unittest.TestCase):
    """Verify normal, boundary, failure, and worked-example regression cases."""

    def test_worked_example_truncates_fourth_token(self) -> None:
        result = example.preflight_token_budget("one two three four", budget=3)
        self.assertEqual(result.budget, 3)
        self.assertEqual(result.total_tokens, 4)
        self.assertEqual(result.retained_tokens, ["one", "two", "three"])
        self.assertEqual(result.removed_tokens, ["four"])
        self.assertEqual(result.removed_count, 1)
        self.assertTrue(result.truncated)
        self.assertIn("teaching approximation", result.tokenizer_note.lower())

    def test_within_budget_retains_all_tokens(self) -> None:
        result = example.preflight_token_budget("clean room great view", budget=5)
        self.assertEqual(result.total_tokens, 4)
        self.assertEqual(result.retained_tokens, ["clean", "room", "great", "view"])
        self.assertEqual(result.removed_tokens, [])
        self.assertEqual(result.removed_count, 0)
        self.assertFalse(result.truncated)

    def test_exact_budget_boundary_has_no_truncation(self) -> None:
        result = example.preflight_token_budget("one two three", budget=3)
        self.assertEqual(result.retained_tokens, ["one", "two", "three"])
        self.assertEqual(result.removed_count, 0)
        self.assertFalse(result.truncated)

    def test_empty_input_retains_none(self) -> None:
        result = example.preflight_token_budget("", budget=3)
        self.assertEqual(result.total_tokens, 0)
        self.assertEqual(result.retained_tokens, [])
        self.assertEqual(result.removed_tokens, [])
        self.assertEqual(result.removed_count, 0)
        self.assertFalse(result.truncated)

    def test_whitespace_only_input_retains_none(self) -> None:
        result = example.preflight_token_budget("   \t\n  ", budget=3)
        self.assertEqual(result.total_tokens, 0)
        self.assertEqual(result.retained_tokens, [])
        self.assertEqual(result.removed_count, 0)
        self.assertFalse(result.truncated)

    def test_zero_budget_truncates_all_tokens(self) -> None:
        result = example.preflight_token_budget("one two", budget=0)
        self.assertEqual(result.retained_tokens, [])
        self.assertEqual(result.removed_tokens, ["one", "two"])
        self.assertEqual(result.removed_count, 2)
        self.assertTrue(result.truncated)

    def test_negative_budget_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            example.preflight_token_budget("one two", budget=-1)

    def test_non_int_budget_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            example.preflight_token_budget("one two", budget=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            example.preflight_token_budget("one two", budget=1.5)  # type: ignore[arg-type]

    def test_non_string_text_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            example.preflight_token_budget(None, budget=3)  # type: ignore[arg-type]

    def test_cli_default_worked_example_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = example.main([])
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["retained_tokens"], ["one", "two", "three"])
        self.assertEqual(payload["removed_count"], 1)
        self.assertTrue(payload["truncated"])
        self.assertIn("teaching approximation", payload["tokenizer_note"].lower())


if __name__ == "__main__":
    unittest.main()
