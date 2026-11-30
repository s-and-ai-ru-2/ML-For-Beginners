import math
import os
import subprocess
import sys
import unittest

import example

HERE = os.path.dirname(os.path.abspath(__file__))
T = [1, 2, 3]
P = [1, 3, 2]


class TestNormal(unittest.TestCase):
    def test_exact_example(self):
        r = example.evaluate(T, P)
        self.assertAlmostEqual(r["mae"], 2 / 3)
        self.assertAlmostEqual(r["rmse"], math.sqrt(2 / 3))

    def test_identical_arrays_give_zero(self):
        r = example.evaluate([1, 2, 3], [1, 2, 3])
        self.assertEqual(r["mae"], 0.0)
        self.assertEqual(r["rmse"], 0.0)

    def test_rmse_not_below_mae(self):
        for t, p in (([1, 2, 3], [1, 3, 2]), ([0, 0], [1, 5]), ([2.5], [2.0])):
            r = example.evaluate(t, p)
            self.assertGreaterEqual(r["rmse"] + 1e-12, r["mae"])

    def test_cli_output_matches_readme(self):
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True).stdout
        self.assertEqual(out, (
            "valid: MAE=0.666667 RMSE=0.816497\n"
            "identical: MAE=0.000000 RMSE=0.000000\n"
            "length_mismatch: ERROR length mismatch: truth has 3 values, "
            "prediction has 2\n"
            "missing_value: ERROR prediction[1] is missing (None)\n"
            "empty: ERROR empty input: need at least one "
            "(truth, prediction) pair\n"
            "recovered: MAE=0.666667 RMSE=0.816497\n"))


class TestBoundary(unittest.TestCase):
    def test_single_pair(self):
        r = example.evaluate([5], [3])
        self.assertEqual((r["mae"], r["rmse"]), (2.0, 2.0))

    def test_negative_and_float_values(self):
        r = example.evaluate([-1.5, 2.5], [-0.5, 0.5])
        self.assertAlmostEqual(r["mae"], 1.5)
        self.assertAlmostEqual(r["rmse"], math.sqrt(2.5))

    def test_rmse_penalizes_large_error(self):
        r = example.evaluate([0, 0, 0, 0], [0, 0, 0, 4])
        self.assertEqual((r["mae"], r["rmse"]), (1.0, 2.0))

    def test_tuple_inputs(self):
        r = example.evaluate((1, 2, 3), (1, 3, 2))
        self.assertAlmostEqual(r["mae"], 2 / 3)


class TestFailure(unittest.TestCase):
    def test_length_mismatch(self):
        with self.assertRaises(example.MetricInputError) as cm:
            example.mae([1, 2, 3], [1, 2])
        self.assertEqual(
            str(cm.exception),
            "length mismatch: truth has 3 values, prediction has 2")

    def test_empty_input(self):
        for fn in (example.mae, example.rmse):
            with self.assertRaises(example.MetricInputError) as cm:
                fn([], [])
            self.assertTrue(str(cm.exception).startswith("empty input"))

    def test_empty_vs_nonempty_is_mismatch(self):
        with self.assertRaises(example.MetricInputError) as cm:
            example.rmse([], [1])
        self.assertTrue(str(cm.exception).startswith("length mismatch"))

    def test_missing_value_is_named(self):
        with self.assertRaises(example.MetricInputError) as cm:
            example.mae([1, 2, 3], [1, None, 3])
        self.assertEqual(str(cm.exception), "prediction[1] is missing (None)")
        with self.assertRaises(example.MetricInputError) as cm:
            example.mae([None, 2, 3], [1, 2, 3])
        self.assertEqual(str(cm.exception), "truth[0] is missing (None)")

    def test_nan_and_inf_rejected(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(example.MetricInputError):
                example.evaluate([1, 2], [1, bad])

    def test_non_numeric_and_bool_rejected(self):
        for bad in ("3", True, [1]):
            with self.assertRaises(example.MetricInputError):
                example.evaluate([1, 2], [1, bad])

    def test_non_sequence_rejected(self):
        for bad in (None, 5, "abc"):
            with self.assertRaises(example.MetricInputError):
                example.evaluate(bad, [1])

    def test_error_is_a_value_error(self):
        self.assertTrue(issubclass(example.MetricInputError, ValueError))


class TestRecovery(unittest.TestCase):
    def test_valid_call_after_each_invalid_one(self):
        invalid = [([1, 2, 3], [1, 2]), ([], []), ([1, 2, 3], [1, None, 3]),
                   ([1, 2], [1, float("nan")])]
        for t, p in invalid:
            with self.assertRaises(example.MetricInputError):
                example.evaluate(t, p)
            r = example.evaluate(T, P)  # next valid input works
            self.assertAlmostEqual(r["mae"], 2 / 3)
            self.assertAlmostEqual(r["rmse"], math.sqrt(2 / 3))

    def test_no_state_leaks_between_calls(self):
        before = example.evaluate(T, P)
        with self.assertRaises(example.MetricInputError):
            example.evaluate([1], [])
        self.assertEqual(example.evaluate(T, P), before)


if __name__ == "__main__":
    unittest.main()
