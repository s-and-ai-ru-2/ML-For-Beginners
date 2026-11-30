import os
import subprocess
import sys
import unittest

import example

HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = "one two three four"


class TestNormal(unittest.TestCase):
    def test_exact_example(self):
        r = example.preflight(TEXT, 3)
        self.assertEqual(r["retained"], ["one", "two", "three"])
        self.assertEqual(r["removed"], 1)
        self.assertEqual(r["total"], 4)
        self.assertTrue(r["truncated"])

    def test_empty_input_retains_none(self):
        r = example.preflight("", 3)
        self.assertEqual(r["retained"], [])
        self.assertEqual((r["total"], r["removed"]), (0, 0))
        self.assertFalse(r["truncated"])
        self.assertEqual(example.retention_ratio(r), 1.0)

    def test_three_configurations(self):
        rows = example.compare(example.COMPARE_TEXT, example.COMPARE_BUDGETS)
        got = [(x["budget"], x["retained_count"], x["removed"]) for x in rows]
        self.assertEqual(got, [(2, 2, 6), (4, 4, 4), (8, 8, 0)])
        ratios = [x["retention_ratio"] for x in rows]
        for a, b in zip(ratios, (0.25, 0.5, 1.0)):
            self.assertAlmostEqual(a, b)

    def test_cli_output_matches_readme(self):
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True).stdout
        self.assertEqual(out, (
            "tokenizer: whitespace split (teaching approximation, "
            "not a real model tokenizer)\n"
            "basic: budget=3 total=4 retained=['one', 'two', 'three'] "
            "removed=1 truncated=True\n"
            "empty: budget=3 total=0 retained=[] removed=0 truncated=False\n"
            "zero_budget: budget=0 total=2 retained=[] removed=2 "
            "truncated=True\n"
            "negative_budget: ERROR budget must be a non-negative integer, "
            "got -1\n"
            "recovered: budget=3 total=4 retained=['one', 'two', 'three'] "
            "removed=1 truncated=True\n"
            "compare budget=2: retained=2 removed=6 retention_ratio=0.250\n"
            "compare budget=4: retained=4 removed=4 retention_ratio=0.500\n"
            "compare budget=8: retained=8 removed=0 retention_ratio=1.000\n"))


class TestBoundary(unittest.TestCase):
    def test_zero_budget(self):
        r = example.preflight("one two", 0)
        self.assertEqual((r["retained"], r["removed"]), ([], 2))
        self.assertTrue(r["truncated"])

    def test_budget_equal_to_length(self):
        r = example.preflight(TEXT, 4)
        self.assertEqual(r["retained"], ["one", "two", "three", "four"])
        self.assertEqual(r["removed"], 0)
        self.assertFalse(r["truncated"])

    def test_budget_larger_than_length(self):
        r = example.preflight(TEXT, 100)
        self.assertEqual(len(r["retained"]), 4)
        self.assertEqual(r["removed"], 0)

    def test_whitespace_variants(self):
        r = example.preflight("  one\ttwo\n three  ", 2)
        self.assertEqual(r["total"], 3)
        self.assertEqual(r["retained"], ["one", "two"])
        self.assertEqual(r["removed"], 1)

    def test_punctuation_is_not_split(self):
        # Teaching approximation: real tokenizers would split differently.
        self.assertEqual(example.tokenize("Hello, world!"),
                         ["Hello,", "world!"])
        self.assertEqual(example.tokenize("don't stop"), ["don't", "stop"])

    def test_retained_is_ordered_prefix(self):
        tokens = example.tokenize(example.COMPARE_TEXT)
        for b in range(0, 10):
            r = example.preflight(example.COMPARE_TEXT, b)
            self.assertEqual(r["retained"], tokens[:b])


class TestFailure(unittest.TestCase):
    def test_negative_budget_message(self):
        with self.assertRaises(example.PreflightError) as cm:
            example.preflight(TEXT, -1)
        self.assertEqual(
            str(cm.exception),
            "budget must be a non-negative integer, got -1")

    def test_non_integer_budget_rejected(self):
        for bad in (3.0, "3", None, True, [3]):
            with self.assertRaises(example.PreflightError):
                example.preflight(TEXT, bad)

    def test_non_string_text_rejected(self):
        for bad in (None, 5, ["a"]):
            with self.assertRaises(example.PreflightError):
                example.preflight(bad, 3)

    def test_error_is_a_value_error(self):
        self.assertTrue(issubclass(example.PreflightError, ValueError))


class TestTradeOff(unittest.TestCase):
    def test_counts_add_up(self):
        for b in range(0, 11):
            r = example.preflight(example.COMPARE_TEXT, b)
            self.assertEqual(len(r["retained"]) + r["removed"], r["total"])
            self.assertLessEqual(len(r["retained"]), b)

    def test_removed_never_increases_with_budget(self):
        removed = [example.preflight(example.COMPARE_TEXT, b)["removed"]
                   for b in range(0, 11)]
        self.assertEqual(removed, sorted(removed, reverse=True))
        ratios = [example.retention_ratio(
            example.preflight(example.COMPARE_TEXT, b)) for b in range(0, 11)]
        self.assertEqual(ratios, sorted(ratios))


class TestRecovery(unittest.TestCase):
    def test_valid_call_after_invalid(self):
        before = example.preflight(TEXT, 3)
        for bad_text, bad_budget in ((TEXT, -1), (TEXT, "3"), (None, 3)):
            with self.assertRaises(example.PreflightError):
                example.preflight(bad_text, bad_budget)
            self.assertEqual(example.preflight(TEXT, 3), before)


if __name__ == "__main__":
    unittest.main()
