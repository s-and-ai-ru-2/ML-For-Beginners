"""Unit tests for R37-T049 binary classification evaluation and assessment checks."""

import unittest

from example import evaluate_binary_classification, run_applied_assessment_checks


class TestClassificationEvaluation(unittest.TestCase):
    def test_q1_predict_output_fixture(self) -> None:
        res = evaluate_binary_classification([1, 1, 0, 0], [1, 0, 1, 0])
        self.assertEqual(res["tp"], 1)
        self.assertEqual(res["fn"], 1)
        self.assertEqual(res["fp"], 1)
        self.assertEqual(res["tn"], 1)
        self.assertEqual(res["precision"], 0.5)
        self.assertEqual(res["recall"], 0.5)

    def test_q2_diagnose_swapped_label_order(self) -> None:
        # True positives=1, FN=2, FP=0 -> precision=1.0, recall=1/3
        correct = evaluate_binary_classification([1, 1, 1, 0], [1, 0, 0, 0])
        swapped = evaluate_binary_classification([1, 0, 0, 0], [1, 1, 1, 0])
        self.assertEqual(correct["fn"], swapped["fp"])
        self.assertEqual(correct["fp"], swapped["fn"])
        self.assertAlmostEqual(correct["precision"], 1.0)
        self.assertAlmostEqual(correct["recall"], 1.0 / 3.0)
        self.assertAlmostEqual(swapped["precision"], 1.0 / 3.0)
        self.assertAlmostEqual(swapped["recall"], 1.0)

    def test_q3_boundary_zero_positive_predictions_policy(self) -> None:
        res = evaluate_binary_classification([1, 1, 0, 0], [0, 0, 0, 0])
        self.assertEqual(res["tp"], 0)
        self.assertEqual(res["fp"], 0)
        self.assertEqual(res["precision"], 0.0)
        self.assertEqual(res["recall"], 0.0)
        self.assertEqual(res["zero_division_policy"], "return_zero")

        with self.assertRaises(ZeroDivisionError):
            evaluate_binary_classification(
                [1, 1, 0, 0], [0, 0, 0, 0], zero_division_policy="raise"
            )

    def test_boundary_zero_actual_positives_recall_policy(self) -> None:
        res = evaluate_binary_classification([0, 0, 0, 0], [1, 0, 0, 0])
        self.assertEqual(res["tp"], 0)
        self.assertEqual(res["fn"], 0)
        self.assertEqual(res["fp"], 1)
        self.assertEqual(res["precision"], 0.0)
        self.assertEqual(res["recall"], 0.0)

        with self.assertRaises(ZeroDivisionError):
            evaluate_binary_classification(
                [0, 0, 0, 0], [1, 0, 0, 0], zero_division_policy="raise"
            )

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_binary_classification([], [])
        with self.assertRaises(ValueError):
            evaluate_binary_classification([1, 0], [1])
        with self.assertRaises(ValueError):
            evaluate_binary_classification([1, 2], [1, 0])
        with self.assertRaises(ValueError):
            evaluate_binary_classification([True, False], [1, 0])
        with self.assertRaises(ValueError):
            evaluate_binary_classification([1, 0], [1, 0], zero_division_policy="ignore")

    def test_assessment_runner_matches_expected(self) -> None:
        checks = run_applied_assessment_checks()
        self.assertEqual(checks["q1_predict_output"]["precision"], 0.5)
        self.assertEqual(checks["q3_boundary_zero_predictions"]["precision"], 0.0)


if __name__ == "__main__":
    unittest.main()
