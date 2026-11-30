# Verification Evidence — R37-T044

- **Tool versions:** `Python 3.14.7`
- **Inputs:** Centroids [(0,0), (4,0)], Points [(1,0), (3,0), (2,0)]; invalid-dimension point [(1,2,3)].
- **Expected:** Assignments [0, 1, 0]; invalid-dimensional points raise ValueError.
- **Command:** `python3 -m unittest discover -s 5-Clustering/1-Visualize/applied-labs/r37-t044 -p "test_*.py" -v`

## Actual Example Output

```
=== Nearest-centroid assignment ===
Centroids: [(0, 0), (4, 0)]
Points:    [(1, 0), (3, 0), (2, 0)]
Tie rule:  first-centroid (lowest index) wins

Point 0 (1, 0):
  d²(centroid 0) = 1 ← nearest
  d²(centroid 1) = 9

Point 1 (3, 0):
  d²(centroid 0) = 9
  d²(centroid 1) = 1 ← nearest

Point 2 (2, 0):
  d²(centroid 0) = 4 (TIE) ← nearest
  d²(centroid 1) = 4 (TIE)

Assignments: [0, 1, 0]
Expected:    [0, 1, 0]

Invariant: each point is assigned to the centroid with the smallest
squared Euclidean distance, with ties broken by first-centroid rule.
```

## Actual Test Output

```
test_wrong_assignment_would_fail (test_example.TestDeliberateFailure.test_wrong_assignment_would_fail)
If point (1,0) were assigned to C1 instead of C0, this would catch it. ... ok
test_invariant_all_points (test_example.TestInvariant.test_invariant_all_points)
For every point, the assigned centroid index must correspond to the ... ok
test_1d_point_rejected (test_example.TestNearestCentroidAssignment.test_1d_point_rejected)
A 1D point with 2D centroids raises ValueError. ... ok
test_core_specification (test_example.TestNearestCentroidAssignment.test_core_specification)
Centroids (0,0),(4,0): points (1,0),(3,0),(2,0) map to 0,1,0. ... ok
test_invalid_dimension_rejected (test_example.TestNearestCentroidAssignment.test_invalid_dimension_rejected)
A point with wrong dimensionality raises ValueError. ... ok
test_no_centroids_rejected (test_example.TestNearestCentroidAssignment.test_no_centroids_rejected)
No centroids raises ValueError. ... ok
test_point_1_0_distances (test_example.TestNearestCentroidAssignment.test_point_1_0_distances)
Point (1,0): d²(C0)=1, d²(C1)=9 → nearest is C0. ... ok
test_point_2_0_tie_first_centroid_wins (test_example.TestNearestCentroidAssignment.test_point_2_0_tie_first_centroid_wins)
Point (2,0): d²(C0)=4, d²(C1)=4 → TIE, first-centroid rule → C0. ... ok
test_point_3_0_distances (test_example.TestNearestCentroidAssignment.test_point_3_0_distances)
Point (3,0): d²(C0)=9, d²(C1)=1 → nearest is C1. ... ok
test_point_at_centroid (test_example.TestNearestCentroidAssignment.test_point_at_centroid)
A point exactly on a centroid has distance 0. ... ok
test_diagonal (test_example.TestSquaredEuclideanDistance.test_diagonal) ... ok
test_same_point (test_example.TestSquaredEuclideanDistance.test_same_point) ... ok
test_unit_distance (test_example.TestSquaredEuclideanDistance.test_unit_distance) ... ok
test_trace_matches_assignments (test_example.TestStateTrace.test_trace_matches_assignments)
Every trace step's assigned_centroid matches the assignments list. ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.000s

OK
```
