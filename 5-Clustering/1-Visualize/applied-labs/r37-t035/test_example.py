"""Tests for R37-T035. Run from the repo root:

    python3 -m unittest discover -s 5-Clustering/1-Visualize/applied-labs/r37-t035 -p "test_*.py" -v
"""

import math
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import example  # noqa: E402

C = example.CENTROIDS


class TestWorkedCase(unittest.TestCase):
    def test_worked_case(self):
        self.assertEqual(example.assign([(1, 0), (3, 0), (2, 0)], C), [0, 1, 0])

    def test_tie_goes_to_first_centroid(self):
        self.assertEqual(example.local_squared_euclidean((2, 0), C[0]),
                         example.local_squared_euclidean((2, 0), C[1]))
        self.assertEqual(example.assign([(2, 0)], C), [0])

    def test_local_adapter_is_deterministic(self):
        runs = {tuple(example.assign(example.POINTS, C)) for _ in range(20)}
        self.assertEqual(runs, {(0, 1, 0)})


class TestInterface(unittest.TestCase):
    def test_assign_only_uses_the_injected_service(self):
        rec = example.RecordingAdapter()
        example.assign(example.POINTS, C, service=rec)
        # 3 points x 2 centroids, every call goes through the interface
        self.assertEqual(len(rec.calls), 6)
        self.assertEqual(rec.calls[0], ((1, 0), (0, 0)))

    def test_swapping_adapter_changes_result(self):
        # A stub "service" that says everything is closest to centroid 1.
        def always_second(point, centroid):
            return 0.0 if tuple(centroid) == (4, 0) else 1.0

        self.assertEqual(example.assign(example.POINTS, C, service=always_second), [1, 1, 1])

    def test_validation_happens_before_any_service_call(self):
        rec = example.RecordingAdapter()
        with self.assertRaises(ValueError):
            example.assign([(1, 0), (1, 0, 0)], C, service=rec)
        self.assertEqual(rec.calls, [])


class TestInvalidAndFailures(unittest.TestCase):
    def test_wrong_dimensions_rejected(self):
        for bad in [(1, 0, 0), (1,), ()]:
            with self.subTest(point=bad):
                with self.assertRaises(ValueError):
                    example.assign([bad], C)

    def test_bad_centroid_rejected(self):
        with self.assertRaises(ValueError):
            example.assign([(1, 0)], [(0, 0, 0)])

    def test_no_centroids_rejected(self):
        with self.assertRaises(ValueError):
            example.assign([(1, 0)], [])

    def test_service_outage_becomes_service_error(self):
        def offline(p, c):
            raise ConnectionError("down")

        with self.assertRaises(example.ServiceError):
            example.assign(example.POINTS, C, service=offline)

    def test_invalid_service_values_rejected(self):
        for value in (-1.0, math.nan, math.inf, "3", None, True):
            with self.subTest(value=value):
                with self.assertRaises(example.ServiceError):
                    example.assign([(1, 0)], C, service=lambda p, c, v=value: v)

    def test_empty_points(self):
        self.assertEqual(example.assign([], C), [])


class TestDeliberatelyWrong(unittest.TestCase):
    def test_wrong_adapter_fails_worked_case(self):
        # Bug: adapter measures only the y-difference, so every point ties.
        def y_only(p, c):
            return (p[1] - c[1]) ** 2

        self.assertNotEqual(example.assign(example.POINTS, C, service=y_only),
                            example.EXPECTED)

    def test_negated_adapter_fails_worked_case(self):
        def farthest(p, c):
            return 100 - example.local_squared_euclidean(p, c)

        self.assertNotEqual(example.assign(example.POINTS, C, service=farthest),
                            example.EXPECTED)


class TestFreshProcess(unittest.TestCase):
    def test_script_exits_zero(self):
        result = subprocess.run([sys.executable, os.path.join(HERE, "example.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("labels=[0, 1, 0]", result.stdout)
        self.assertIn("simulated outage -> ServiceError", result.stdout)
        self.assertIn("MOCK", result.stdout)

    def test_planted_wrong_expectation_exits_nonzero(self):
        code = ("import sys, example\n"
                "example.EXPECTED = [0, 1, 1]\n"
                "sys.exit(example.main())\n")
        result = subprocess.run([sys.executable, "-c", code], cwd=HERE,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stderr)


if __name__ == "__main__":
    unittest.main()
