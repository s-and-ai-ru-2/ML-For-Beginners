"""
R37-T044: Nearest-centroid assignment — invariant and state trace.

Extends 5-Clustering/1-Visualize/README.md.

Assign 2D points to two fixed centroids using squared Euclidean distance and
a declared first-centroid tie rule.

This is a **local teaching fixture** demonstrating the core assignment step of
k-means clustering. It is NOT a full clustering algorithm (no centroid update,
no iteration, no convergence check).

Tie-breaking rule: when a point is equidistant from multiple centroids, it is
assigned to the centroid with the **lowest index** (first-centroid wins).
"""


def squared_euclidean_distance(p, c):
    """Compute squared Euclidean distance between two points of equal dimension."""
    return sum((pi - ci) ** 2 for pi, ci in zip(p, c))


def assign_to_nearest_centroid(points, centroids):
    """
    Assign each point to its nearest centroid using squared Euclidean distance.

    Tie-breaking: first-centroid (lowest index) wins.

    Args:
        points: list of tuples, each a 2D point (x, y).
        centroids: list of tuples, each a 2D centroid (x, y).

    Returns:
        A dict with:
            - "assignments": list of centroid indices, one per point
            - "distances": list of dicts mapping centroid index to squared distance
            - "trace": list of step-by-step trace records for each point

    Raises:
        ValueError: If any point has a different dimensionality than the centroids.
    """
    if not centroids:
        raise ValueError("At least one centroid is required")

    centroid_dim = len(centroids[0])
    assignments = []
    all_distances = []
    trace = []

    for i, point in enumerate(points):
        if len(point) != centroid_dim:
            raise ValueError(
                f"Point {i} has dimension {len(point)}, "
                f"expected {centroid_dim} (matching centroids)"
            )

        distances = {}
        for j, centroid in enumerate(centroids):
            distances[j] = squared_euclidean_distance(point, centroid)

        # First-centroid tie rule: min() returns the first minimum
        nearest = min(distances, key=lambda idx: distances[idx])

        step = {
            "point_index": i,
            "point": point,
            "distances": dict(distances),
            "assigned_centroid": nearest,
            "is_tie": sum(1 for d in distances.values() if d == distances[nearest]) > 1,
        }

        assignments.append(nearest)
        all_distances.append(distances)
        trace.append(step)

    return {
        "assignments": assignments,
        "distances": all_distances,
        "trace": trace,
    }


if __name__ == "__main__":
    centroids = [(0, 0), (4, 0)]
    points = [(1, 0), (3, 0), (2, 0)]

    print("=== Nearest-centroid assignment ===")
    print(f"Centroids: {centroids}")
    print(f"Points:    {points}")
    print(f"Tie rule:  first-centroid (lowest index) wins")
    print()

    result = assign_to_nearest_centroid(points, centroids)

    for step in result["trace"]:
        print(f"Point {step['point_index']} {step['point']}:")
        for ci, dist in step["distances"].items():
            marker = " ← nearest" if ci == step["assigned_centroid"] else ""
            tie = " (TIE)" if step["is_tie"] and dist == min(step["distances"].values()) else ""
            print(f"  d²(centroid {ci}) = {dist}{tie}{marker}")
        print()

    print(f"Assignments: {result['assignments']}")
    print(f"Expected:    [0, 1, 0]")
    print()
    print("Invariant: each point is assigned to the centroid with the smallest")
    print("squared Euclidean distance, with ties broken by first-centroid rule.")
