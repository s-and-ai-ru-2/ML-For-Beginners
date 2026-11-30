"""Tests for R37-T033. Run from the repo root:

    python3 -m unittest discover -s 5-Clustering/2-K-Means/applied-labs/r37-t033 -p "test_*.py" -v
"""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import example  # noqa: E402

C = example.WORKED_CENTROIDS


class TestWorkedCase(unittest.TestCase):
    def test_worked_case_direct(self):
        self.assertEqual(example.assign_direct([(1, 0), (3, 0), (2, 0)], C), [0, 1, 0])

    def test_worked_case_bisector(self):
        self.assertEqual(example.assign_bisector([(1, 0), (3, 0), (2, 0)], C), [0, 1, 0])

    def test_tie_goes_to_first_centroid(self):
        self.assertEqual(example.squared_distance((2, 0), C[0]), example.squared_distance((2, 0), C[1]))
        self.assertEqual(example.assign_direct([(2, 0)], C), [0])
        # Reversing the centroid order flips the tie winner too.
        self.assertEqual(example.assign_direct([(2, 0)], list(reversed(C))), [0])
        self.assertEqual(example.assign_direct([(1, 0)], list(reversed(C))), [1])


class TestCompareApproaches(unittest.TestCase):
    def test_table_matches_both_approaches(self):
        pts = list(example.EXPECTED_TABLE)
        expected = [example.EXPECTED_TABLE[p] for p in pts]
        self.assertEqual(example.assign_direct(pts, C), expected)
        self.assertEqual(example.assign_bisector(pts, C), expected)

    def test_grid_agreement_on_several_centroid_pairs(self):
        # Integer grid so that ties are hit exactly (no float rounding).
        grid = [(x, y) for x in range(-5, 6) for y in range(-5, 6)]
        for cents in [C, [(1, 1), (-2, 3)], [(0, 0), (0, 0)], [(-3, -3), (3, 3)]]:
            with self.subTest(centroids=cents):
                self.assertEqual(
                    example.assign_direct(grid, cents),
                    example.assign_bisector(grid, cents),
                )

    def test_compare_reports_all_agree(self):
        rows = example.compare(list(example.EXPECTED_TABLE), C)
        self.assertTrue(all(r[4] for r in rows))


class TestInvalid(unittest.TestCase):
    def test_3d_point_rejected(self):
        with self.assertRaises(ValueError):
            example.assign_direct([(1, 0, 0)], C)
        with self.assertRaises(ValueError):
            example.assign_bisector([(1, 0, 0)], C)

    def test_1d_point_rejected(self):
        with self.assertRaises(ValueError):
            example.assign_direct([(1,)], C)

    def test_bad_centroid_rejected(self):
        with self.assertRaises(ValueError):
            example.assign_direct([(1, 0)], [(0, 0), (4,)])

    def test_non_numeric_rejected(self):
        with self.assertRaises(ValueError):
            example.assign_direct([("1", 0)], C)

    def test_no_centroids_rejected(self):
        with self.assertRaises(ValueError):
            example.assign_direct([(1, 0)], [])

    def test_empty_points_is_empty_result(self):
        self.assertEqual(example.assign_direct([], C), [])


class TestDeliberatelyWrong(unittest.TestCase):
    def test_last_centroid_tie_rule_is_caught(self):
        def wrong_tie(points, cents):
            out = []
            for p in points:
                ds = [example.squared_distance(p, c) for c in cents]
                m = min(ds)
                out.append(max(i for i, d in enumerate(ds) if d == m))  # last, not first
            return out

        pts = list(example.EXPECTED_TABLE)
        expected = [example.EXPECTED_TABLE[p] for p in pts]
        self.assertNotEqual(wrong_tie(pts, C), expected)

    def test_manhattan_distance_is_caught(self):
        # Manhattan distance disagrees with squared Euclidean off-axis.
        def manhattan(points, cents):
            return [min(range(len(cents)),
                        key=lambda i: abs(p[0] - cents[i][0]) + abs(p[1] - cents[i][1]))
                    for p in points]

        grid = [(x, y) for x in range(-5, 6) for y in range(-5, 6)]
        cents = [(1, 1), (-2, 3)]
        self.assertNotEqual(manhattan(grid, cents), example.assign_direct(grid, cents))


class TestFreshProcess(unittest.TestCase):
    def test_script_exits_zero(self):
        result = subprocess.run([sys.executable, os.path.join(HERE, "example.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("-> [0, 1, 0]", result.stdout)
        self.assertIn("rejected (1, 0, 0)", result.stdout)
        self.assertIn("all three sources agree", result.stdout)

    def test_planted_wrong_table_entry_exits_nonzero(self):
        code = ("import sys, example\n"
                "example.EXPECTED_TABLE[(2, 0)] = 1\n"
                "sys.exit(example.main())\n")
        result = subprocess.run([sys.executable, "-c", code], cwd=HERE,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stderr)


if __name__ == "__main__":
    unittest.main()
