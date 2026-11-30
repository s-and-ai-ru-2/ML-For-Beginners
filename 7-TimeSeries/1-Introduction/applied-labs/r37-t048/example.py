"""R37-T048: Chronological 60/20/20 split with timestamp validation and recovery.

Illustrates time order, forecast origin, and leakage prevention for
``7-TimeSeries/1-Introduction/README.md`` using Python 3 standard library only.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Dict, List, Mapping, Sequence


def _parse_timestamp(value: object) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing or empty timestamp")
    try:
        return datetime.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(f"invalid ISO timestamp: {value!r}") from exc


def chronological_split(
    observations: Sequence[Mapping[str, object]],
) -> Dict[str, List[Dict[str, object]]]:
    """Validate unique timestamps, sort chronologically, and split 60/20/20."""
    if not observations:
        raise ValueError("observations must be non-empty")

    parsed: List[tuple] = []
    seen_timestamps = set()
    for idx, obs in enumerate(observations):
        if "timestamp" not in obs:
            raise ValueError(f"observation at index {idx} is missing 'timestamp'")
        ts = _parse_timestamp(obs["timestamp"])
        if ts in seen_timestamps:
            raise ValueError(f"duplicate timestamp rejected: {obs['timestamp']}")
        seen_timestamps.add(ts)
        parsed.append((ts, dict(obs)))

    n = len(parsed)
    if n < 5:
        raise ValueError(f"need at least 5 observations for 60/20/20 split, got {n}")
    if len({ts.tzinfo is not None for ts, _ in parsed}) > 1:
        raise ValueError("cannot mix timezone-naive and timezone-aware timestamps")

    parsed.sort(key=lambda item: item[0])
    ordered = [item[1] for item in parsed]

    train_end = max(1, int(round(n * 0.6)))
    val_end = max(train_end + 1, int(round(n * 0.8)))
    if val_end >= n:
        val_end = n - 1
        train_end = min(train_end, val_end - 1)

    return {
        "train": ordered[:train_end],
        "validation": ordered[train_end:val_end],
        "test": ordered[val_end:],
    }


def build_ten_point_fixture(shuffled: bool = False) -> List[Dict[str, object]]:
    """Build a synthetic 10-observation hourly series."""
    ordered = [
        {"timestamp": f"2024-01-01T{hour:02d}:00:00", "load": 2400.0 + hour * 25.0}
        for hour in range(10)
    ]
    if not shuffled:
        return ordered
    # Deterministic permutation to prove sorting before splitting
    indices = [5, 0, 9, 2, 7, 1, 8, 3, 6, 4]
    return [ordered[i] for i in indices]


def demonstrate_failure_and_recovery() -> Dict[str, object]:
    """Exercise a documented duplicate-timestamp failure and recover on valid input."""
    invalid_fixture = [
        {"timestamp": "2024-01-01T00:00:00", "load": 2400.0},
        {"timestamp": "2024-01-01T01:00:00", "load": 2425.0},
        {"timestamp": "2024-01-01T01:00:00", "load": 2450.0},
        {"timestamp": "2024-01-01T03:00:00", "load": 2475.0},
        {"timestamp": "2024-01-01T04:00:00", "load": 2500.0},
    ]

    failure_record: Dict[str, object]
    try:
        chronological_split(invalid_fixture)
        failure_record = {"raised": False}
    except ValueError as exc:
        failure_record = {
            "raised": True,
            "error_type": type(exc).__name__,
            "message": str(exc),
            "explanation": (
                "Duplicate timestamps make forecast-origin ordering ambiguous and "
                "must be rejected before splitting."
            ),
        }

    valid_shuffled = build_ten_point_fixture(shuffled=True)
    split = chronological_split(valid_shuffled)

    return {
        "failure_case": failure_record,
        "recovery_case": {
            "input_count": len(valid_shuffled),
            "counts": {
                "train": len(split["train"]),
                "validation": len(split["validation"]),
                "test": len(split["test"]),
            },
            "train_last_ts": split["train"][-1]["timestamp"],
            "validation_first_ts": split["validation"][0]["timestamp"],
            "test_first_ts": split["test"][0]["timestamp"],
        },
    }


if __name__ == "__main__":
    print(json.dumps(demonstrate_failure_and_recovery(), indent=2))
