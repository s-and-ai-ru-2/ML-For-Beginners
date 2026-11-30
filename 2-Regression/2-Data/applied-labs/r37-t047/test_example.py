"""Unit tests for R37-T047 regression evaluation (MAE and RMSE)."""

import math
import unittest

from example import compare_controlled_configurations, evaluate_regression_errors


class TestRegressionEvaluation(unittest.TestCase):
    def test_contract_fixture(self) -> None:
        res = evaluate_regression_errors([1, 2, 3], [1, 3, 2])
        self.assertAlmostEqual(res["mae"], 2.0 / 3.0, places=12)
        self.assertAlmostEqual(res["rmse"], math.sqrt(2.0 / 3.0), places=12)

    def test_identical_arrays_give_zero(self) -> None:
        res = evaluate_regression_errors([1.5, 2.5, 3.5], [1.5, 2.5, 3.5])
        self.assertEqual(res["mae"], 0.0)
        self.assertEqual(res["rmse"], 0.0)

    def test_boundary_single_element_and_negative_values(self) -> None:
        single = evaluate_regression_errors([-2.5], [1.5])
        self.assertEqual(single["mae"], 4.0)
        self.assertEqual(single["rmse"], 4.0)
        self.assertEqual(single["rmse_minus_mae"], 0.0)

    def test_rejects_empty_inputs(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_regression_errors([], [])

    def test_rejects_mismatched_lengths(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_regression_errors([1.0, 2.0], [1.0])

    def test_rejects_non_finite_and_bool_values(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_regression_errors([1.0, float("nan")], [1.0, 2.0])
        with self.assertRaises(ValueError):
            evaluate_regression_errors([1.0, float("inf")], [1.0, 2.0])
        with self.assertRaises(ValueError):
            evaluate_regression_errors([True, 2.0], [1.0, 2.0])

    def test_controlled_configurations_tradeoff(self) -> None:
        comparison = compare_controlled_configurations()
        self.assertEqual(len(comparison), 3)
        identical, uniform, outlier = comparison
        self.assertEqual(identical["mae"], 0.0)
        self.assertEqual(identical["rmse"], 0.0)
        self.assertAlmostEqual(uniform["mae"], 2.0 / 3.0, places=12)
        self.assertAlmostEqual(uniform["rmse"], math.sqrt(2.0 / 3.0), places=12)
        self.assertAlmostEqual(outlier["mae"], 2.0 / 3.0, places=12)
        self.assertAlmostEqual(outlier["rmse"], math.sqrt(8.0 / 3.0), places=12)
        self.assertGreater(outlier["rmse_minus_mae"], uniform["rmse_minus_mae"])


if __name__ == "__main__":
    unittest.main()
