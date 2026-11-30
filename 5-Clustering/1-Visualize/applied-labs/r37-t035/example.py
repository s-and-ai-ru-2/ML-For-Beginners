"""R37-T035: nearest-centroid assignment behind an offline service adapter.

In a real system, the distance (or embedding/similarity) calculation might
come from an external service - a remote API, a vector database, a GPU
library. This example puts that dependency behind a small callable
interface, and supplies a deterministic LOCAL adapter so everything runs
offline.

    DistanceService = Callable[[point, centroid], float]

The assignment code (assign) only ever talks to that interface. Swapping in
a real service would mean writing another adapter with the same signature.

Contract
--------
* Points and centroids are 2D tuples of numbers; anything else -> ValueError.
* local_squared_euclidean is the deterministic local adapter:
  (x1-x2)**2 + (y1-y2)**2.
* Tie rule: equal distances go to the FIRST centroid (lowest index).
* If the service raises, or returns something that is not a finite number
  >= 0, assign raises ServiceError (it never guesses a label).

Worked case: centroids (0,0),(4,0); points (1,0),(3,0),(2,0) -> 0, 1, 0.

MOCK DISCLAIMER - what the local adapter does NOT establish about a real
service: network latency and timeouts, retries and rate limits,
authentication, availability/outages, batching behaviour, cost, version
changes, or the real service's floating-point precision. It only shows that
the assignment logic is correct GIVEN correct distances.
"""

import math
import sys


class ServiceError(RuntimeError):
    """The distance service failed or returned an unusable value."""


def _check_2d(p, what):
    if not isinstance(p, (tuple, list)) or len(p) != 2:
        raise ValueError(f"{what} must be 2D, got {p!r}")
    for v in p:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"{what} coordinates must be numbers, got {p!r}")


def local_squared_euclidean(point, centroid):
    """Deterministic local adapter (no network, no randomness)."""
    return (point[0] - centroid[0]) ** 2 + (point[1] - centroid[1]) ** 2


def _call_service(service, point, centroid):
    try:
        d = service(point, centroid)
    except Exception as exc:  # any adapter failure becomes one error type
        raise ServiceError(f"distance service failed: {exc}") from exc
    if isinstance(d, bool) or not isinstance(d, (int, float)) or \
            not math.isfinite(d) or d < 0:
        raise ServiceError(f"distance service returned invalid value {d!r}")
    return d


def assign(points, centroids, service=local_squared_euclidean):
    """Assign each point to its nearest centroid using `service` for distances."""
    if not centroids:
        raise ValueError("need at least one centroid")
    for c in centroids:
        _check_2d(c, "centroid")
    for p in points:  # validate everything before calling the service
        _check_2d(p, "point")
    labels = []
    for p in points:
        best_i, best_d = 0, _call_service(service, p, centroids[0])
        for i in range(1, len(centroids)):
            d = _call_service(service, p, centroids[i])
            if d < best_d:  # strict '<' -> first centroid wins ties
                best_i, best_d = i, d
        labels.append(best_i)
    return labels


class RecordingAdapter:
    """Wraps another adapter and records every call (for tests and demos)."""

    def __init__(self, inner=local_squared_euclidean):
        self.inner = inner
        self.calls = []

    def __call__(self, point, centroid):
        self.calls.append((tuple(point), tuple(centroid)))
        return self.inner(point, centroid)


CENTROIDS = [(0, 0), (4, 0)]
POINTS = [(1, 0), (3, 0), (2, 0)]
EXPECTED = [0, 1, 0]


def main():
    recorder = RecordingAdapter()
    labels = assign(POINTS, CENTROIDS, service=recorder)
    print(f"centroids={CENTROIDS} points={POINTS}")
    print(f"labels={labels} (expected {EXPECTED})")
    print(f"service calls={len(recorder.calls)} (adapter: local, deterministic - MOCK)")
    for bad in [(1, 0, 0), (1,)]:
        try:
            assign([bad], CENTROIDS)
        except ValueError as exc:
            print(f"rejected {bad}: {exc}")

    def offline(point, centroid):
        raise ConnectionError("simulated outage")

    try:
        assign(POINTS, CENTROIDS, service=offline)
    except ServiceError as exc:
        print(f"simulated outage -> ServiceError: {exc}")

    if labels != EXPECTED:
        print(f"FAIL: expected {EXPECTED}, got {labels}", file=sys.stderr)
        return 1
    print("OK: worked case matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
