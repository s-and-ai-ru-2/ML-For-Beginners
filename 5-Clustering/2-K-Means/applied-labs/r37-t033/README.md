# R37-T033: Nearest-centroid assignment (comparing two approaches)

A small, local example for the [K-Means clustering](../../README.md) lesson. It assigns 2D points to two **fixed** centroids using squared Euclidean distance. It then checks the result three independent ways on identical inputs.

**Prerequisites:** Python 3.8+ only. No extra packages, no dataset, no model download, no GPU or network.

> **Note:** This is not a full K-Means run. The centroids are fixed by hand and never updated, so the example shows only the "assign each sample to the nearest centroid" step from the lesson. It makes no claim about clustering quality on the lesson's music dataset.

## How this connects to the lesson

The lesson describes K-Means as a loop. First it **assigns each sample to the nearest centroid**, then it recomputes the centroids, and it repeats until they stop moving. This lab isolates that first step and makes three details explicit that scikit-learn handles for you:

- **Distance calculation:** squared Euclidean, `(x1-x2)² + (y1-y2)²`. The square root is skipped because it doesn't change which centroid is nearest.
- **Ties:** a point equally close to both centroids goes to the **first** centroid (lowest index).
- **Shape validation:** any point or centroid that isn't exactly 2D is rejected with `ValueError`.

## The two approaches

| Approach | How it decides |
|---|---|
| `assign_direct` | Computes the distance to every centroid and keeps the first minimum. It uses a strict `<`, so ties stay with the earlier centroid. |
| `assign_bisector` | An independent algebraic test for exactly two centroids `a` and `b`. A point goes to `a` when `2·p·(b−a) ≤ |b|² − |a|²`, which means it sits on `a`'s side of the perpendicular bisector. A point exactly on the line also goes to `a`. |
| `EXPECTED_TABLE` | Hand-worked answers for the worked centroids. |

## Fixture and expected output

Centroids `(0,0)` and `(4,0)`:

| Point | d² to (0,0) | d² to (4,0) | Assigned |
|---|---|---|---|
| (1,0) | 1 | 9 | **0** |
| (3,0) | 9 | 1 | **1** |
| (2,0) | 4 | 4 | **0** (tie goes to the first centroid) |
| (2,5) | 29 | 29 | 0 (tie, on the bisector) |
| (2.001,0) | 4.004 | 3.996 | 1 |
| (1,0,0) | | | rejected: not 2D |

From the repository root:

```bash
python3 5-Clustering/2-K-Means/applied-labs/r37-t033/example.py
```

The output prints a table comparing `direct`, `bisector` and `table` for each point. It then shows `worked case [(1, 0), (3, 0), (2, 0)] -> [0, 1, 0]`, the rejected 1D and 3D points, and finally `OK: 9 points, all three sources agree` (exit code 0). If any source disagrees, the script exits with code 1.

## Tests

```bash
python3 -m unittest discover -s 5-Clustering/2-K-Means/applied-labs/r37-t033 -p "test_*.py" -v
```

- The tests compare both approaches on an 11×11 integer grid, using four different centroid pairs (including identical centroids). An integer grid means ties are hit exactly.
- They confirm that two deliberately wrong versions are caught: a "last centroid wins" tie rule, and Manhattan distance.
- They check that a planted wrong entry in the table makes the script exit non-zero in a fresh process.

## Where the simplifications stop

- **Two fixed centroids, no update step.** Real K-Means iterates, and the result depends on the starting centroids (scikit-learn uses k-means++ with several restarts).
- **The bisector method works only for 2 centroids.** For k > 2, only the direct method applies.
- **Exact ties are rare with real-valued data.** Floating-point rounding can also decide a "near tie" differently from exact arithmetic.
- **The lesson scales its features before clustering.** Here the raw coordinates are used as-is.
