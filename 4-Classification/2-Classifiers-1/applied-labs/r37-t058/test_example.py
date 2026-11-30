"""Unit and regression tests for binary classification evaluation and recovery."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import unittest

import example


class TestClassificationEvaluation(unittest.TestCase):
    """Verify confusion matrix, zero-denominator policy, and failure/recovery."""

    def test_balanced_fixture_confusion_matrix_and_metrics(self) -> None:
        metrics = example.evaluate_binary_classification(
            y_true=[1, 1, 0, 0],
            y_pred=[1, 0, 1, 0],
        )
        self.assertEqual(metrics.tp, 1)
        self.assertEqual(metrics.fn, 1)
        self.assertEqual(metrics.fp, 1)
        self.assertEqual(metrics.tn, 1)
        self.assertEqual(metrics.precision, 0.5)
        self.assertEqual(metrics.recall, 0.5)
        self.assertEqual(metrics.zero_denominator_policy, example.ZERO_DENOMINATOR_POLICY)

    def test_no_positive_predictions_gives_zero_precision(self) -> None:
        metrics = example.evaluate_binary_classification(
            y_true=[1, 0, 0],
            y_pred=[0, 0, 0],
        )
        self.assertEqual(metrics.tp, 0)
        self.assertEqual(metrics.fn, 1)
        self.assertEqual(metrics.fp, 0)
        self.assertEqual(metrics.tn, 2)
        self.assertEqual(metrics.precision, 0.0)
        self.assertEqual(metrics.recall, 0.0)

    def test_no_actual_positives_gives_zero_recall(self) -> None:
        metrics = example.evaluate_binary_classification(
            y_true=[0, 0],
            y_pred=[1, 0],
        )
        self.assertEqual(metrics.tp, 0)
        self.assertEqual(metrics.fn, 0)
        self.assertEqual(metrics.fp, 1)
        self.assertEqual(metrics.tn, 1)
        self.assertEqual(metrics.precision, 0.0)
        self.assertEqual(metrics.recall, 0.0)

    def test_missing_or_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            example.evaluate_binary_classification(None, [1, 0])
        with self.assertRaises(ValueError):
            example.evaluate_binary_classification([], [])
        with self.assertRaises(ValueError):
            example.evaluate_binary_classification([1, 0], [1])
        with self.assertRaises(ValueError):
            example.evaluate_binary_classification([1, None, 0], [1, 0, 0])
        with self.assertRaises(ValueError):
            example.evaluate_binary_classification([1, 2], [1, 0])
        with self.assertRaises(ValueError):
            example.evaluate_binary_classification([True, 0], [1, 0])

    def test_failure_and_recovery_batch_workflow(self) -> None:
        results = example.evaluate_batch_with_recovery(example.DEFAULT_FIXTURE_BATCHES)
        self.assertEqual(len(results), 3)

        self.assertEqual(results[0]["name"], "baseline_balanced")
        self.assertEqual(results[0]["status"], "ok")
        self.assertEqual(results[0]["metrics"]["tp"], 1)
        self.assertEqual(results[0]["metrics"]["precision"], 0.5)
        self.assertEqual(results[0]["metrics"]["recall"], 0.5)

        self.assertEqual(results[1]["name"], "invalid_missing_data")
        self.assertEqual(results[1]["status"], "error")
        self.assertEqual(results[1]["error_type"], "ValueError")
        self.assertIn("invalid label at index 1", results[1]["error_message"])

        self.assertEqual(results[2]["name"], "recovery_no_positive_predictions")
        self.assertEqual(results[2]["status"], "ok")
        self.assertEqual(results[2]["metrics"]["precision"], 0.0)
        self.assertEqual(results[2]["metrics"]["recall"], 0.0)

    def test_cli_outputs_expected_json_report(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(len(payload["results"]), 3)
        self.assertEqual(payload["results"][0]["metrics"]["precision"], 0.5)
        self.assertEqual(payload["results"][1]["status"], "error")
        self.assertEqual(payload["results"][2]["status"], "ok")
        self.assertEqual(payload["results"][2]["metrics"]["precision"], 0.0)


if __name__ == "__main__":
    unittest.main()
