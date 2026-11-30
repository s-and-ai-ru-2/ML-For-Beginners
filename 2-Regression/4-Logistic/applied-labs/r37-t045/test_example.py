"""
Tests for R37-T045: Classification evaluation — offline service adapter.

Tests the confusion matrix, precision, recall, zero-denominator policy,
adapter pattern, and deliberate failure detection.
"""
import unittest
from example import LocalEvaluator, run_evaluation, ClassificationEvaluator


class TestLocalEvaluator(unittest.TestCase):
    """Test the local evaluator adapter."""

    def setUp(self):
        self.evaluator = LocalEvaluator()

    def test_core_specification(self):
        """
        y_true=[1,1,0,0], y_pred=[1,0,1,0] gives
        TP=1, FN=1, FP=1, TN=1, precision=0.5, recall=0.5.
        """
        result = self.evaluator.evaluate([1, 1, 0, 0], [1, 0, 1, 0])
        self.assertEqual(result["tp"], 1)
        self.assertEqual(result["fn"], 1)
        self.assertEqual(result["fp"], 1)
        self.assertEqual(result["tn"], 1)
        self.assertAlmostEqual(result["precision"], 0.5)
        self.assertAlmostEqual(result["recall"], 0.5)

    def test_no_positive_predictions_precision_zero(self):
        """
        Zero-denominator policy: no positive predictions → precision=0.
        """
        result = self.evaluator.evaluate([1, 0], [0, 0])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(result["fp"], 0)
        self.assertEqual(result["precision"], 0)

    def test_no_actual_positives_recall_zero(self):
        """
        Zero-denominator policy: no actual positives → recall=0.
        """
        result = self.evaluator.evaluate([0, 0], [1, 0])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(result["fn"], 0)
        self.assertEqual(result["recall"], 0)

    def test_perfect_classifier(self):
        """All predictions correct → precision=1.0, recall=1.0."""
        result = self.evaluator.evaluate([1, 0, 1, 0], [1, 0, 1, 0])
        self.assertEqual(result["tp"], 2)
        self.assertEqual(result["tn"], 2)
        self.assertEqual(result["fp"], 0)
        self.assertEqual(result["fn"], 0)
        self.assertAlmostEqual(result["precision"], 1.0)
        self.assertAlmostEqual(result["recall"], 1.0)

    def test_all_wrong(self):
        """All predictions wrong."""
        result = self.evaluator.evaluate([1, 1, 0, 0], [0, 0, 1, 1])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(result["fn"], 2)
        self.assertEqual(result["fp"], 2)
        self.assertEqual(result["tn"], 0)
        self.assertEqual(result["precision"], 0)
        self.assertEqual(result["recall"], 0)

    def test_length_mismatch_rejected(self):
        """Different-length inputs raise ValueError."""
        with self.assertRaises(ValueError):
            self.evaluator.evaluate([1, 0], [1])

    def test_non_binary_rejected(self):
        """Non-binary values raise ValueError."""
        with self.assertRaises(ValueError):
            self.evaluator.evaluate([1, 2], [0, 1])

    def test_empty_inputs(self):
        """Empty inputs: no predictions, all zero."""
        result = self.evaluator.evaluate([], [])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(result["precision"], 0)
        self.assertEqual(result["recall"], 0)


class TestAdapterPattern(unittest.TestCase):
    """Test the callable interface and adapter pattern."""

    def test_local_evaluator_is_classification_evaluator(self):
        """LocalEvaluator is a ClassificationEvaluator."""
        evaluator = LocalEvaluator()
        self.assertIsInstance(evaluator, ClassificationEvaluator)

    def test_run_evaluation_uses_interface(self):
        """run_evaluation works through the evaluator interface."""
        evaluator = LocalEvaluator()
        result = run_evaluation(evaluator, [1, 1, 0, 0], [1, 0, 1, 0])
        self.assertEqual(result["tp"], 1)
        self.assertAlmostEqual(result["precision"], 0.5)

    def test_custom_adapter(self):
        """A custom adapter can be substituted."""

        class ConstantEvaluator(ClassificationEvaluator):
            def evaluate(self, y_true, y_pred):
                return {"tp": 99, "fn": 0, "fp": 0, "tn": 0,
                        "precision": 1.0, "recall": 1.0}

        result = run_evaluation(ConstantEvaluator(), [1], [1])
        self.assertEqual(result["tp"], 99)


class TestDeliberateFailure(unittest.TestCase):
    """Verify that a wrong result makes the test fail."""

    def test_wrong_precision_would_fail(self):
        """
        If precision were computed as 0.75 instead of 0.5, this test
        would catch it.
        """
        evaluator = LocalEvaluator()
        result = evaluator.evaluate([1, 1, 0, 0], [1, 0, 1, 0])
        self.assertNotAlmostEqual(result["precision"], 0.75)
        self.assertAlmostEqual(result["precision"], 0.5)


if __name__ == "__main__":
    unittest.main()
