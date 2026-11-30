# R37-T035: Nearest-centroid assignment (offline service adapter)

A small, local example for the [Introduction to clustering](../../README.md) lesson. It assigns 2D points to two fixed centroids using squared Euclidean distance. The distance calculation is treated as an **external dependency**: it sits behind a small callable interface, and a **deterministic local adapter** is supplied so everything runs offline.

**Prerequisites:** Python 3.8+ only. No extra packages, no dataset, no model download, no GPU, no network and no API keys.

> **⚠️ Mock adapter.** `local_squared_euclidean` stands in for whatever might compute distances in a real system, such as a remote API, a vector database or a GPU library. It shows only that the assignment logic is correct *given correct distances*. It does **not** establish anything about a real service's:
> - latency or timeouts
> - retries or rate limits
> - authentication
> - outages
> - batching
> - cost
> - version changes
> - floating-point precision

## How this connects to the lesson

The lesson's **centroid clustering** section explains that each point belongs to the cluster whose centre is nearest. It also says that K-Means minimizes squared distance. This lab implements exactly that rule and makes three details explicit:

- **Distance calculation:** `(x1-x2)² + (y1-y2)²`, provided through the adapter.
- **Ties:** equal distances go to the **first** centroid (lowest index).
- **Shape validation:** points or centroids that aren't exactly 2D raise `ValueError`. All inputs are validated *before* the service is called.

## The interface

```python
DistanceService = Callable[[point, centroid], float]   # must return a finite number >= 0

assign(points, centroids, service=local_squared_euclidean) -> list[int]
```

`assign` never computes distances itself. To use a real service, you would write another function with the same signature. If the service raises an error, or returns a negative, NaN, infinite or non-numeric value, `assign` raises `ServiceError` rather than guessing a label.

## Fixture and expected output

Centroids `(0,0)` and `(4,0)`:

| Point | d² to (0,0) | d² to (4,0) | Assigned |
|---|---|---|---|
| (1,0) | 1 | 9 | **0** |
| (3,0) | 9 | 1 | **1** |
| (2,0) | 4 | 4 | **0** (tie goes to the first centroid) |
| (1,0,0) / (1,) | | | rejected: not 2D |

From the repository root:

```bash
python3 5-Clustering/1-Visualize/applied-labs/r37-t035/example.py
```

```
centroids=[(0, 0), (4, 0)] points=[(1, 0), (3, 0), (2, 0)]
labels=[0, 1, 0] (expected [0, 1, 0])
service calls=6 (adapter: local, deterministic - MOCK)
rejected (1, 0, 0): point must be 2D, got (1, 0, 0)
rejected (1,): point must be 2D, got (1,)
simulated outage -> ServiceError: distance service failed: simulated outage
OK: worked case matches
```

The script exits with code 0. If the labels don't match the expected result, it exits with code 1.

## Tests

```bash
python3 -m unittest discover -s 5-Clustering/1-Visualize/applied-labs/r37-t035 -p "test_*.py" -v
```

- The tests confirm that `assign` reaches distances *only* through the injected service: a recording adapter sees all 6 calls, and swapping in a stub changes the result.
- They check that validation happens before any service call, and that outages and invalid return values become `ServiceError`.
- They confirm that deliberately wrong adapters (y-only distance, and "farthest" instead of nearest) fail the worked case.
- In a fresh process, a planted wrong expected value makes the script exit with code 1.

## Where the simplifications stop

- **Only the assignment step, with fixed centroids.** No centroids are learned, and the lesson's Nigerian music data isn't used.
- **The adapter is called once per point–centroid pair.** Real services usually batch these calls.
- **The outage is simulated** by raising an exception. Real failures can be slow, partial or intermittent.
