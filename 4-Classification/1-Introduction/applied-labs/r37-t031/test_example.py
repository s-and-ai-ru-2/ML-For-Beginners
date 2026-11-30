"""Tests for R37-T031. Run from the repo root:

    python3 -m unittest discover -s 4-Classification/1-Introduction/applied-labs/r37-t031 -p "test_*.py" -v
"""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import example  # noqa: E402

SCRIPT = os.path.join(HERE, "example.py")


def run_cli(*args):
    """Run example.py in a fresh Python process."""
    return subprocess.run(
        [sys.executable, SCRIPT, *args], capture_output=True, text=True
    )


def check_worked_case(precision_fn, recall_fn):
    """Shared check: raises AssertionError if the worked case is wrong."""
    yt, yp = [1, 1, 0, 0], [1, 0, 1, 0]
    assert precision_fn(yt, yp) == 0.5, "precision should be 0.5"
    assert recall_fn(yt, yp) == 0.5, "recall should be 0.5"
    assert precision_fn(yt, [1, 0, 0, 0]) == 1.0, "precision should be 1.0"
    assert recall_fn(yt, [1, 0, 0, 0]) == 0.5, "recall should be 0.5"


class TestNormal(unittest.TestCase):
    def test_worked_case_confusion_matrix(self):
        cm = example.confusion_matrix([1, 1, 0, 0], [1, 0, 1, 0])
        self.assertEqual(cm, {"TP": 1, "FN": 1, "FP": 1, "TN": 1})

    def test_worked_case_precision_recall(self):
        check_worked_case(example.precision, example.recall)

    def test_label_order_matters(self):
        # Swapping y_true and y_pred swaps FP/FN, so precision and recall swap.
        yt, yp = [1, 1, 1, 0], [1, 0, 0, 0]
        self.assertEqual(example.precision(yt, yp), 1.0)
        self.assertAlmostEqual(example.recall(yt, yp), 1 / 3)
        self.assertAlmostEqual(example.precision(yp, yt), 1 / 3)
        self.assertEqual(example.recall(yp, yt), 1.0)

    def test_imbalanced_classes(self):
        # 1 positive in 10: predicting all-negative is 90% accurate but recall is 0.
        yt = [1] + [0] * 9
        yp = [0] * 10
        self.assertEqual(example.recall(yt, yp), 0.0)
        self.assertEqual(example.precision(yt, yp), 0.0)


class TestBoundary(unittest.TestCase):
    def test_no_positive_predictions_precision_is_zero(self):
        self.assertEqual(example.precision([1, 1, 0, 0], [0, 0, 0, 0]), 0.0)

    def test_no_actual_positives_recall_is_zero(self):
        self.assertEqual(example.recall([0, 0, 0, 0], [1, 0, 1, 0]), 0.0)

    def test_perfect_predictions(self):
        self.assertEqual(example.precision([1, 0, 1], [1, 0, 1]), 1.0)
        self.assertEqual(example.recall([1, 0, 1], [1, 0, 1]), 1.0)

    def test_single_sample(self):
        self.assertEqual(
            example.confusion_matrix([1], [1]), {"TP": 1, "FN": 0, "FP": 0, "TN": 0}
        )


class TestFailure(unittest.TestCase):
    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            example.confusion_matrix([1, 0], [1])

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            example.confusion_matrix([], [])

    def test_non_binary_label_raises(self):
        with self.assertRaises(ValueError):
            example.confusion_matrix([1, 2], [1, 0])

    def test_deliberately_wrong_result_is_caught(self):
        # A buggy precision that forgets FP (= TP / TP) must fail the check.
        def wrong_precision(yt, yp):
            cm = example.confusion_matrix(yt, yp)
            return 1.0 if cm["TP"] else 0.0

        with self.assertRaises(AssertionError):
            check_worked_case(wrong_precision, example.recall)


class TestCliFreshProcess(unittest.TestCase):
    def test_default_run_prints_worked_cases(self):
        result = run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("TP=1 FN=1 FP=1 TN=1", result.stdout)
        self.assertIn("precision=0.50 recall=0.50", result.stdout)
        self.assertIn("precision=0.00 recall=0.00", result.stdout)

    def test_matching_expectation_exits_zero(self):
        result = run_cli("--y-true", "1,1,0,0", "--y-pred", "1,0,1,0",
                         "--expect-precision", "0.5", "--expect-recall", "0.5")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_wrong_expectation_exits_nonzero(self):
        result = run_cli("--y-true", "1,1,0,0", "--y-pred", "1,0,1,0",
                         "--expect-precision", "0.9")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stderr)

    def test_invalid_input_exits_nonzero(self):
        result = run_cli("--y-true", "1,1,0", "--y-pred", "1,0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error", result.stderr)


if __name__ == "__main__":
    unittest.main()
