import os
import subprocess
import sys
import unittest

import example

HERE = os.path.dirname(os.path.abspath(__file__))


class TestNormal(unittest.TestCase):
    def test_exact_example(self):
        r = example.evaluate([1, 1, 0, 0], [1, 0, 1, 0])
        self.assertEqual((r["TP"], r["FN"], r["FP"], r["TN"]), (1, 1, 1, 1))
        self.assertEqual(r["precision"], 0.5)
        self.assertEqual(r["recall"], 0.5)

    def test_cli_output_matches_readme(self):
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True).stdout
        self.assertEqual(out, (
            "y_true=[1, 1, 0, 0]\n"
            "y_pred=[1, 0, 1, 0]\n"
            "TP=1 FN=1 FP=1 TN=1\n"
            "precision=0.5 recall=0.5\n"))

    def test_argument_order_matters(self):
        # Swapping true/predicted swaps FN and FP.
        r = example.confusion_counts([1, 1, 1, 0], [1, 0, 0, 0])
        s = example.confusion_counts([1, 0, 0, 0], [1, 1, 1, 0])
        self.assertEqual((r["FN"], r["FP"]), (2, 0))
        self.assertEqual((s["FN"], s["FP"]), (0, 2))


class TestBoundary(unittest.TestCase):
    def test_no_positive_predictions_precision_zero(self):
        r = example.evaluate([1, 1, 0, 0], [0, 0, 0, 0])
        self.assertEqual((r["TP"], r["FN"], r["FP"], r["TN"]), (0, 2, 0, 2))
        self.assertEqual(r["precision"], 0.0)  # 0/0 -> policy
        self.assertEqual(r["recall"], 0.0)

    def test_no_actual_positives_recall_zero(self):
        r = example.evaluate([0, 0, 0], [1, 0, 0])
        self.assertEqual(r["recall"], 0.0)  # 0/0 -> policy
        self.assertEqual(r["precision"], 0.0)  # TP=0, FP=1 -> 0/1

    def test_perfect(self):
        r = example.evaluate([1, 0, 1, 0], [1, 0, 1, 0])
        self.assertEqual((r["precision"], r["recall"]), (1.0, 1.0))

    def test_class_imbalance_accuracy_is_misleading(self):
        # 1 positive in 10; classifier predicts all negative.
        y_true = [1] + [0] * 9
        y_pred = [0] * 10
        r = example.evaluate(y_true, y_pred)
        accuracy = (r["TP"] + r["TN"]) / len(y_true)
        self.assertEqual(accuracy, 0.9)
        self.assertEqual(r["recall"], 0.0)


class TestFailure(unittest.TestCase):
    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            example.evaluate([1, 0], [1])

    def test_empty(self):
        with self.assertRaises(ValueError):
            example.evaluate([], [])

    def test_non_binary_label(self):
        with self.assertRaises(ValueError):
            example.evaluate([1, 2], [1, 0])
        with self.assertRaises(ValueError):
            example.evaluate([1, True], [1, 0])


if __name__ == "__main__":
    unittest.main()
