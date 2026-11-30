"""Tests for R37-T032. Run from the repo root:

    python3 -m unittest discover -s 4-Classification/3-Classifiers-2/applied-labs/r37-t032 -p "test_*.py" -v
"""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import example  # noqa: E402


class TestWorkedCase(unittest.TestCase):
    def test_worked_case(self):
        self.assertEqual(example.evaluate([1, 1, 0, 0], [1, 0, 1, 0]), (1, 1, 1, 1, 0.5, 0.5))

    def test_no_positive_predictions_precision_zero(self):
        *_, p, r = example.evaluate([1, 1, 0, 0], [0, 0, 0, 0])
        self.assertEqual(p, 0.0)


class TestFixtureTable(unittest.TestCase):
    def test_fixture_covers_all_kinds(self):
        kinds = {row[0] for row in example.FIXTURE}
        self.assertEqual(kinds, {"valid", "boundary", "invalid"})

    def test_every_fixture_row_matches(self):
        self.assertEqual(example.check_fixture(), [])

    def test_each_row_individually(self):
        for kind, name, yt, yp, expected in example.FIXTURE:
            with self.subTest(name=name):
                if expected == "ValueError":
                    with self.assertRaises(ValueError):
                        example.evaluate(yt, yp)
                else:
                    self.assertEqual(example.evaluate(yt, yp), expected)


class TestBoundaryDecision(unittest.TestCase):
    def test_denominator_zero_is_zero(self):
        self.assertEqual(example.ratio(0, 0), 0.0)

    def test_denominator_one_uses_formula(self):
        # Just past the boundary: TP+FP = 1 must not be treated as "zero".
        self.assertEqual(example.ratio(1, 1), 1.0)
        self.assertEqual(example.ratio(0, 1), 0.0)

    def test_smallest_valid_input(self):
        self.assertEqual(example.evaluate([1], [1]), (1, 0, 0, 0, 1.0, 1.0))


class TestDeliberatelyWrong(unittest.TestCase):
    def test_policy_of_one_is_caught(self):
        # Using 1.0 (instead of 0.0) for a zero denominator must fail the fixture.
        def wrong_policy(yt, yp):
            tp, fp, fn, tn = example.confusion_matrix(yt, yp)
            p = tp / (tp + fp) if tp + fp else 1.0
            r = tp / (tp + fn) if tp + fn else 1.0
            return tp, fp, fn, tn, p, r

        names = [f[0] for f in example.check_fixture(wrong_policy)]
        self.assertIn("no positive predictions (TP+FP=0)", names)

    def test_swapped_fp_fn_is_caught(self):
        def swapped(yt, yp):
            tp, fp, fn, tn, p, r = example.evaluate(yt, yp)
            return tp, fn, fp, tn, r, p

        self.assertNotEqual(example.check_fixture(swapped), [])

    def test_missing_validation_is_caught(self):
        def no_validation(yt, yp):
            return (0, 0, 0, 0, 0.0, 0.0)

        names = [f[0] for f in example.check_fixture(no_validation)]
        self.assertIn("empty input", names)


class TestFreshProcess(unittest.TestCase):
    def test_script_exits_zero_and_reports_rows(self):
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"OK: {len(example.FIXTURE)} fixture rows match", result.stdout)
        self.assertIn("rejected", result.stdout)

    def test_broken_fixture_exits_nonzero(self):
        code = (
            "import sys, example\n"
            "example.FIXTURE.append(('valid','planted wrong row',[1],[1],(0,0,0,0,0.0,0.0)))\n"
            "sys.exit(example.main())\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL planted wrong row", result.stderr)


if __name__ == "__main__":
    unittest.main()
