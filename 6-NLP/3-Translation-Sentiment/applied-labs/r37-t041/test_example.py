"""
Tests for R37-T041: Token-budget preflight — boundary-case lesson extension.

Emphasizes the smallest valid, boundary and invalid cases.
Explains the exact boundary decision for each test.
"""
import unittest
from example import token_budget_preflight


class TestTokenBudgetPreflight(unittest.TestCase):
    """Test suite for the whitespace token-budget preflight checker."""

    # --- Core specification tests ---

    def test_budget_3_with_four_tokens(self):
        """
        Boundary: budget is exactly one less than the total token count.
        'one two three four' has 4 tokens; budget=3 retains the first 3
        and reports 1 removed token.
        """
        result = token_budget_preflight("one two three four", budget=3)
        self.assertEqual(result["retained_tokens"], ["one", "two", "three"])
        self.assertEqual(result["removed_count"], 1)
        self.assertEqual(result["total_tokens"], 4)
        self.assertFalse(result["within_budget"])

    def test_empty_input_retains_none(self):
        """
        Smallest valid input: empty string has zero tokens.
        Any non-negative budget retains nothing and removes nothing.
        """
        result = token_budget_preflight("", budget=5)
        self.assertEqual(result["retained_tokens"], [])
        self.assertEqual(result["removed_count"], 0)
        self.assertEqual(result["total_tokens"], 0)
        self.assertTrue(result["within_budget"])

    def test_negative_budget_rejected(self):
        """
        Invalid case: a negative budget must raise ValueError.
        There is no valid interpretation of retaining fewer than zero tokens.
        """
        with self.assertRaises(ValueError):
            token_budget_preflight("hello", budget=-1)

    # --- Boundary cases ---

    def test_budget_zero(self):
        """
        Boundary: budget=0 means retain nothing.
        All tokens are removed. This is the smallest valid budget.
        """
        result = token_budget_preflight("hello world", budget=0)
        self.assertEqual(result["retained_tokens"], [])
        self.assertEqual(result["removed_count"], 2)
        self.assertEqual(result["total_tokens"], 2)
        self.assertFalse(result["within_budget"])

    def test_budget_equals_token_count(self):
        """
        Boundary: budget exactly equals the number of tokens.
        Everything is retained; nothing is removed. within_budget is True.
        """
        result = token_budget_preflight("a b c", budget=3)
        self.assertEqual(result["retained_tokens"], ["a", "b", "c"])
        self.assertEqual(result["removed_count"], 0)
        self.assertTrue(result["within_budget"])

    def test_budget_exceeds_token_count(self):
        """
        Budget larger than the token count: all tokens retained, no truncation.
        """
        result = token_budget_preflight("a b", budget=100)
        self.assertEqual(result["retained_tokens"], ["a", "b"])
        self.assertEqual(result["removed_count"], 0)
        self.assertTrue(result["within_budget"])

    def test_single_token_budget_1(self):
        """
        Smallest non-trivial case: 1 token with budget=1. Exact fit.
        """
        result = token_budget_preflight("hello", budget=1)
        self.assertEqual(result["retained_tokens"], ["hello"])
        self.assertEqual(result["removed_count"], 0)
        self.assertTrue(result["within_budget"])

    def test_whitespace_only_input(self):
        """
        Edge case: input with only whitespace produces zero tokens.
        """
        result = token_budget_preflight("   ", budget=3)
        self.assertEqual(result["retained_tokens"], [])
        self.assertEqual(result["total_tokens"], 0)
        self.assertTrue(result["within_budget"])

    # --- Deliberate failure detection ---

    def test_deliberate_wrong_result_fails(self):
        """
        Verify that a deliberate wrong expected result makes the test fail.
        We assert the CORRECT result here; if the implementation were wrong,
        this test would catch it.
        """
        result = token_budget_preflight("one two three four", budget=3)
        # If someone changed retained_tokens to include "four", this would fail:
        self.assertNotIn("four", result["retained_tokens"])
        self.assertEqual(result["removed_count"], 1)


if __name__ == "__main__":
    unittest.main()
