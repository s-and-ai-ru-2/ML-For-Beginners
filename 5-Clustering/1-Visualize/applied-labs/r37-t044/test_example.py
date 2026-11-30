"""
Tests for R37-T044: Nearest-centroid assignment — invariant and state trace.

Records intermediate state after each step and tests the invariant linking
that state to the final output.
"""
import unittest
from example import assign_to_nearest_centroid, squared_euclidean_distance


class TestNearestCentroidAssignment(unittest.TestCase):
    """Test nearest-centroid assignment with fixed centroids."""

    def test_core_specification(self):
        """
        Centroids (0,0),(4,0): points (1,0),(3,0),(2,0) map to 0,1,0.
        """
        centroids = [(0, 0), (4, 0)]
        points = [(1, 0), (3, 0), (2, 0)]
        result = assign_to_nearest_centroid(points, centroids)
        self.assertEqual(result["assignments"], [0, 1, 0])

    def test_point_1_0_distances(self):
        """Point (1,0): d²(C0)=1, d²(C1)=9 → nearest is C0."""
        centroids = [(0, 0), (4, 0)]
        result = assign_to_nearest_centroid([(1, 0)], centroids)
        self.assertEqual(result["distances"][0][0], 1)   # d² to (0,0)
        self.assertEqual(result["distances"][0][1], 9)   # d² to (4,0)
        self.assertEqual(result["assignments"][0], 0)

    def test_point_3_0_distances(self):
        """Point (3,0): d²(C0)=9, d²(C1)=1 → nearest is C1."""
        centroids = [(0, 0), (4, 0)]
        result = assign_to_nearest_centroid([(3, 0)], centroids)
        self.assertEqual(result["distances"][0][0], 9)
        self.assertEqual(result["distances"][0][1], 1)
        self.assertEqual(result["assignments"][0], 1)

    def test_point_2_0_tie_first_centroid_wins(self):
        """
        Point (2,0): d²(C0)=4, d²(C1)=4 → TIE, first-centroid rule → C0.
        """
        centroids = [(0, 0), (4, 0)]
        result = assign_to_nearest_centroid([(2, 0)], centroids)
        self.assertEqual(result["distances"][0][0], 4)
        self.assertEqual(result["distances"][0][1], 4)
        self.assertEqual(result["assignments"][0], 0)
        self.assertTrue(result["trace"][0]["is_tie"])

    def test_invalid_dimension_rejected(self):
        """A point with wrong dimensionality raises ValueError."""
        centroids = [(0, 0), (4, 0)]
        with self.assertRaises(ValueError):
            assign_to_nearest_centroid([(1, 2, 3)], centroids)

    def test_1d_point_rejected(self):
        """A 1D point with 2D centroids raises ValueError."""
        centroids = [(0, 0), (4, 0)]
        with self.assertRaises(ValueError):
            assign_to_nearest_centroid([(1,)], centroids)

    def test_no_centroids_rejected(self):
        """No centroids raises ValueError."""
        with self.assertRaises(ValueError):
            assign_to_nearest_centroid([(1, 0)], [])

    def test_point_at_centroid(self):
        """A point exactly on a centroid has distance 0."""
        centroids = [(0, 0), (4, 0)]
        result = assign_to_nearest_centroid([(0, 0)], centroids)
        self.assertEqual(result["distances"][0][0], 0)
        self.assertEqual(result["assignments"][0], 0)


class TestInvariant(unittest.TestCase):
    """Test the invariant: each assignment matches the minimum-distance centroid."""

    def test_invariant_all_points(self):
        """
        For every point, the assigned centroid index must correspond to the
        minimum squared distance, with ties broken by lowest index.
        """
        centroids = [(0, 0), (4, 0)]
        points = [(1, 0), (3, 0), (2, 0), (0, 0), (4, 0)]
        result = assign_to_nearest_centroid(points, centroids)

        for i, step in enumerate(result["trace"]):
            distances = step["distances"]
            assigned = step["assigned_centroid"]
            min_dist = min(distances.values())

            # The assigned centroid must have the minimum distance
            self.assertEqual(distances[assigned], min_dist,
                             f"Point {i}: assigned centroid {assigned} does not "
                             f"have minimum distance")

            # First-centroid tie rule: assigned must be the smallest index
            # among all centroids with the minimum distance
            min_indices = [j for j, d in distances.items() if d == min_dist]
            self.assertEqual(assigned, min(min_indices),
                             f"Point {i}: tie not broken by first-centroid rule")


class TestStateTrace(unittest.TestCase):
    """Verify that the trace records match the final assignments."""

    def test_trace_matches_assignments(self):
        """Every trace step's assigned_centroid matches the assignments list."""
        centroids = [(0, 0), (4, 0)]
        points = [(1, 0), (3, 0), (2, 0)]
        result = assign_to_nearest_centroid(points, centroids)

        for step in result["trace"]:
            idx = step["point_index"]
            self.assertEqual(step["assigned_centroid"], result["assignments"][idx])


class TestDeliberateFailure(unittest.TestCase):
    """Verify that a wrong result makes the test fail."""

    def test_wrong_assignment_would_fail(self):
        """
        If point (1,0) were assigned to C1 instead of C0, this would catch it.
        """
        centroids = [(0, 0), (4, 0)]
        result = assign_to_nearest_centroid([(1, 0)], centroids)
        self.assertNotEqual(result["assignments"][0], 1)
        self.assertEqual(result["assignments"][0], 0)


class TestSquaredEuclideanDistance(unittest.TestCase):
    """Unit tests for the distance function."""

    def test_same_point(self):
        self.assertEqual(squared_euclidean_distance((0, 0), (0, 0)), 0)

    def test_unit_distance(self):
        self.assertEqual(squared_euclidean_distance((0, 0), (1, 0)), 1)

    def test_diagonal(self):
        self.assertEqual(squared_euclidean_distance((0, 0), (3, 4)), 25)


if __name__ == "__main__":
    unittest.main()
