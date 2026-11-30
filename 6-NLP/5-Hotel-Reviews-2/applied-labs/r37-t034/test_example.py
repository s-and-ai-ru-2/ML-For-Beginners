"""Tests for R37-T034. Run from the repo root:

    python3 -m unittest discover -s 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t034 -p "test_*.py" -v
"""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import example  # noqa: E402


class TestWorkedCase(unittest.TestCase):
    def test_budget_3_four_words(self):
        result, _ = example.preflight("one two three four", 3)
        self.assertEqual(result["retained"], ["one", "two", "three"])
        self.assertEqual(result["removed"], ["four"])
        self.assertEqual(result["removed_count"], 1)
        self.assertTrue(result["truncated"])

    def test_empty_input_retains_none(self):
        result, _ = example.preflight("", 3)
        self.assertEqual(result["retained"], [])
        self.assertEqual(result["removed_count"], 0)
        self.assertFalse(result["truncated"])

    def test_negative_budget_rejected(self):
        with self.assertRaises(ValueError):
            example.preflight("one two", -1)


class TestTrace(unittest.TestCase):
    def test_trace_has_every_step_in_order(self):
        _, trace = example.preflight("one two three four", 3)
        self.assertEqual([s["step"] for s in trace],
                         ["input", "tokenize", "compare", "truncate", "report"])

    def test_intermediate_states_worked_case(self):
        _, trace = example.preflight("one two three four", 3)
        self.assertEqual(trace[1]["tokens"], ["one", "two", "three", "four"])
        self.assertEqual(trace[1]["count"], 4)
        self.assertTrue(trace[2]["over_budget"])
        self.assertEqual(trace[3]["retained"], ["one", "two", "three"])
        self.assertEqual(trace[3]["removed"], ["four"])

    def test_invariants_hold_across_many_inputs(self):
        texts = ["", "a", "a b", "one two three four", "  spaced   out\ttext\n",
                 "x " * 50]
        for text in texts:
            for budget in range(0, 8):
                with self.subTest(text=text, budget=budget):
                    result, trace = example.preflight(text, budget)
                    self.assertEqual(example.check_invariants(result, trace), [])


class TestBoundaries(unittest.TestCase):
    def test_exactly_at_budget_not_truncated(self):
        result, trace = example.preflight("one two three", 3)
        self.assertFalse(trace[2]["over_budget"])
        self.assertFalse(result["truncated"])

    def test_one_over_budget_truncated(self):
        result, _ = example.preflight("one two three four", 3)
        self.assertEqual(result["removed_count"], 1)

    def test_budget_zero_retains_none(self):
        result, _ = example.preflight("one two", 0)
        self.assertEqual(result["retained"], [])
        self.assertEqual(result["removed"], ["one", "two"])

    def test_whitespace_only_is_empty(self):
        result, _ = example.preflight("   \t\n ", 2)
        self.assertEqual(result["retained"], [])

    def test_bad_types_rejected(self):
        for budget in (True, 2.5, "3", None):
            with self.subTest(budget=budget):
                with self.assertRaises(ValueError):
                    example.preflight("a b", budget)
        with self.assertRaises(ValueError):
            example.preflight(None, 3)


class TestDeliberatelyWrong(unittest.TestCase):
    def test_lost_token_breaks_I1(self):
        result, trace = example.preflight("one two three four", 3)
        result["removed"] = []  # bug: forgot to report the removed token
        result["removed_count"] = 0
        result["truncated"] = False
        problems = example.check_invariants(result, trace)
        self.assertTrue(any(p.startswith("I1") for p in problems))

    def test_off_by_one_budget_breaks_I2(self):
        result, trace = example.preflight("one two three four", 3)
        result["retained"] = ["one", "two"]          # bug: kept budget-1
        result["removed"] = ["three", "four"]
        result["removed_count"] = 2
        problems = example.check_invariants(result, trace)
        self.assertTrue(any(p.startswith("I2") for p in problems))

    def test_result_not_matching_trace_breaks_I4(self):
        result, trace = example.preflight("one two three four", 3)
        trace[-1]["retained"] = ["one"]
        problems = example.check_invariants(result, trace)
        self.assertTrue(any(p.startswith("I4") for p in problems))


class TestFreshProcess(unittest.TestCase):
    def test_script_exits_zero(self):
        result = subprocess.run([sys.executable, os.path.join(HERE, "example.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("retained=['one', 'two', 'three']", result.stdout)
        self.assertIn("negative budget: rejected", result.stdout)
        self.assertIn("all invariants hold", result.stdout)

    def test_broken_truncation_exits_nonzero(self):
        code = ("import sys, example\n"
                "orig = example.preflight\n"
                "def broken(text, budget):\n"
                "    r, t = orig(text, budget)\n"
                "    r['removed'] = []\n"
                "    return r, t\n"
                "example.preflight = broken\n"
                "sys.exit(example.main())\n")
        result = subprocess.run([sys.executable, "-c", code], cwd=HERE,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stderr)


if __name__ == "__main__":
    unittest.main()
