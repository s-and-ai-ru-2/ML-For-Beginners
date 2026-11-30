"""R37-T033: nearest-centroid assignment - comparing two approaches.

This is the "assign each sample to the nearest centroid" step of K-Means,
with the centroids held fixed. Pure Python, no packages.

Contract
--------
* Points and centroids are 2D tuples of real numbers (int or float).
* Distance is squared Euclidean: (x1-x2)**2 + (y1-y2)**2. No square root is
  needed, because sqrt does not change which distance is smallest.
* Tie rule: if a point is equally close to several centroids, it goes to the
  FIRST of them (the lowest index).
* Any point or centroid that is not exactly 2D is rejected with ValueError.

Worked case: centroids (0,0) and (4,0); points (1,0), (3,0), (2,0) -> 0, 1, 0.
(2,0) is a tie (distance 4 to both), so the first-centroid rule gives 0.

Two approaches on identical inputs
----------------------------------
1. assign_direct      - computes every squared distance and picks the minimum.
2. assign_bisector    - an independent calculation for exactly two centroids.
   For centroids a and b, a point p is at least as close to a as to b when
       2 * p . (b - a) <= |b|^2 - |a|^2
   (p is on a's side of the perpendicular bisector, or on the bisector
   itself, which is where the tie goes to a). This is just the inequality
   |p-a|^2 <= |p-b|^2 with the |p|^2 terms cancelled.
EXPECTED_TABLE is a third, hand-written source of truth.
"""

import sys

WORKED_CENTROIDS = [(0, 0), (4, 0)]
WORKED_POINTS = [(1, 0), (3, 0), (2, 0)]

# Hand-written expected results for WORKED_CENTROIDS: point -> centroid index
EXPECTED_TABLE = {
    (1, 0): 0,   # d0=1,  d1=9
    (3, 0): 1,   # d0=9,  d1=1
    (2, 0): 0,   # d0=4,  d1=4  -> tie, first centroid wins
    (0, 0): 0,   # on centroid 0
    (4, 0): 1,   # on centroid 1
    (2, 5): 0,   # on the bisector x=2 (d0=d1=29) -> tie -> 0
    (2.001, 0): 1,  # just past the bisector
    (-3, 7): 0,
    (10, -2): 1,
}


def _check_2d(p, what):
    if not isinstance(p, (tuple, list)) or len(p) != 2:
        raise ValueError(f"{what} must be 2D, got {p!r}")
    for v in p:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"{what} coordinates must be numbers, got {p!r}")


def squared_distance(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def assign_direct(points, centroids):
    """Approach 1: compute every distance, keep the first minimum."""
    if not centroids:
        raise ValueError("need at least one centroid")
    for c in centroids:
        _check_2d(c, "centroid")
    labels = []
    for p in points:
        _check_2d(p, "point")
        best_i, best_d = 0, squared_distance(p, centroids[0])
        for i in range(1, len(centroids)):
            d = squared_distance(p, centroids[i])
            if d < best_d:  # strict '<' keeps the first centroid on a tie
                best_i, best_d = i, d
        labels.append(best_i)
    return labels


def assign_bisector(points, centroids):
    """Approach 2 (independent): perpendicular-bisector test, two centroids only."""
    if len(centroids) != 2:
        raise ValueError("bisector method needs exactly two centroids")
    a, b = centroids
    _check_2d(a, "centroid")
    _check_2d(b, "centroid")
    rhs = (b[0] ** 2 + b[1] ** 2) - (a[0] ** 2 + a[1] ** 2)
    labels = []
    for p in points:
        _check_2d(p, "point")
        lhs = 2 * (p[0] * (b[0] - a[0]) + p[1] * (b[1] - a[1]))
        labels.append(0 if lhs <= rhs else 1)
    return labels


def compare(points, centroids):
    """Run both approaches and the table on identical inputs.

    Returns a list of rows: (point, direct, bisector, table_or_None, agree)."""
    direct = assign_direct(points, centroids)
    bisect = assign_bisector(points, centroids)
    rows = []
    for p, d, b in zip(points, direct, bisect):
        expected = EXPECTED_TABLE.get(tuple(p)) if centroids == WORKED_CENTROIDS else None
        agree = d == b and (expected is None or expected == d)
        rows.append((tuple(p), d, b, expected, agree))
    return rows


def main():
    points = list(EXPECTED_TABLE)
    print(f"centroids={WORKED_CENTROIDS}")
    print(f"{'point':>12}  direct  bisector  table  agree")
    rows = compare(points, WORKED_CENTROIDS)
    for p, d, b, e, ok in rows:
        print(f"{str(p):>12}  {d:>6}  {b:>8}  {e:>5}  {'yes' if ok else 'NO'}")
    print(f"worked case {WORKED_POINTS} -> {assign_direct(WORKED_POINTS, WORKED_CENTROIDS)}")
    for bad in [(1, 0, 0), (1,)]:
        try:
            assign_direct([bad], WORKED_CENTROIDS)
        except ValueError as exc:
            print(f"rejected {bad}: {exc}")
    if not all(r[4] for r in rows):
        print("FAIL: approaches disagree", file=sys.stderr)
        return 1
    print(f"OK: {len(rows)} points, all three sources agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
