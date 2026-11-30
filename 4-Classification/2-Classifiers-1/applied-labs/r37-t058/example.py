"""Binary classification evaluation with explicit zero-denominator policy and recovery.

This module computes a binary confusion matrix (TP, FN, FP, TN), precision, and
recall from fixed local integer label fixtures using only the Python standard
library. It is a deterministic teaching example (not a trained model).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import Any, Sequence

ZERO_DENOMINATOR_POLICY = (
    "return 0.0 when denominator is zero "
    "(TP + FP == 0 for precision; TP + FN == 0 for recall)"
)


@dataclass(frozen=True)
class BinaryMetrics:
    """Confusion matrix counts and metrics for binary classification."""

    tp: int
    fn: int
    fp: int
    tn: int
    precision: float
    recall: float
    zero_denominator_policy: str


def _validate_binary_labels(
    y_true: Sequence[Any] | None, y_pred: Sequence[Any] | None
) -> tuple[list[int], list[int]]:
    """Validate that y_true and y_pred are non-empty, equal-length 0/1 lists."""
    if y_true is None or y_pred is None:
        raise ValueError("missing input: y_true and y_pred must not be None")
    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError("missing data: y_true and y_pred must not be empty")
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"length mismatch: len(y_true)={len(y_true)} != len(y_pred)={len(y_pred)}"
        )

    clean_true: list[int] = []
    clean_pred: list[int] = []
    for idx, (t, p) in enumerate(zip(y_true, y_pred)):
        if isinstance(t, bool) or isinstance(p, bool):
            raise ValueError(
                f"invalid label at index {idx}: boolean values are not allowed; use 0 or 1"
            )
        if t not in (0, 1) or p not in (0, 1):
            raise ValueError(
                f"invalid label at index {idx}: expected 0 or 1, got y_true={t!r}, y_pred={p!r}"
            )
        clean_true.append(int(t))
        clean_pred.append(int(p))
    return clean_true, clean_pred


def evaluate_binary_classification(
    y_true: Sequence[Any] | None, y_pred: Sequence[Any] | None
) -> BinaryMetrics:
    """Compute TP, FN, FP, TN, precision, and recall with explicit zero-denominator policy."""
    clean_true, clean_pred = _validate_binary_labels(y_true, y_pred)

    tp = sum(1 for t, p in zip(clean_true, clean_pred) if t == 1 and p == 1)
    fn = sum(1 for t, p in zip(clean_true, clean_pred) if t == 1 and p == 0)
    fp = sum(1 for t, p in zip(clean_true, clean_pred) if t == 0 and p == 1)
    tn = sum(1 for t, p in zip(clean_true, clean_pred) if t == 0 and p == 0)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0

    return BinaryMetrics(
        tp=tp,
        fn=fn,
        fp=fp,
        tn=tn,
        precision=precision,
        recall=recall,
        zero_denominator_policy=ZERO_DENOMINATOR_POLICY,
    )


def evaluate_batch_with_recovery(
    batches: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Evaluate a sequence of batches, recording errors and recovering on valid inputs."""
    results: list[dict[str, Any]] = []
    for batch in batches:
        name = str(batch.get("name", "unnamed"))
        try:
            metrics = evaluate_binary_classification(
                batch.get("y_true"), batch.get("y_pred")
            )
            results.append(
                {
                    "name": name,
                    "status": "ok",
                    "metrics": asdict(metrics),
                }
            )
        except ValueError as exc:
            results.append(
                {
                    "name": name,
                    "status": "error",
                    "error_type": type(exc).__name__,
                    "error_message": str(exc),
                }
            )
    return results


DEFAULT_FIXTURE_BATCHES: list[dict[str, Any]] = [
    {
        "name": "baseline_balanced",
        "y_true": [1, 1, 0, 0],
        "y_pred": [1, 0, 1, 0],
    },
    {
        "name": "invalid_missing_data",
        "y_true": [1, None, 0],
        "y_pred": [1, 0, 0],
    },
    {
        "name": "recovery_no_positive_predictions",
        "y_true": [1, 0, 0],
        "y_pred": [0, 0, 0],
    },
]


def main() -> int:
    """Run the default failure-and-recovery fixture and print deterministic JSON."""
    report = {
        "note": "local fixed-label teaching fixture; no trained model or external data",
        "zero_denominator_policy": ZERO_DENOMINATOR_POLICY,
        "results": evaluate_batch_with_recovery(DEFAULT_FIXTURE_BATCHES),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
