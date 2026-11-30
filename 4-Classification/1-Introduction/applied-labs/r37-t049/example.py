"""R37-T049: Binary classification confusion matrix, precision, and recall.

Illustrates predicted/true label order, denominators, and class balance for
``4-Classification/1-Introduction/README.md`` using Python 3 standard library only.
"""

from __future__ import annotations

import json
from typing import Dict, Sequence

ZERO_DIVISION_POLICY = "return_zero"


def evaluate_binary_classification(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    zero_division_policy: str = ZERO_DIVISION_POLICY,
) -> Dict[str, object]:
    """Compute binary confusion matrix, precision, and recall.

    Under ``zero_division_policy == 'return_zero'``, precision defaults to 0.0
    when ``TP + FP == 0`` and recall defaults to 0.0 when ``TP + FN == 0``.
    """
    if zero_division_policy not in ("return_zero", "raise"):
        raise ValueError(f"unsupported zero_division_policy: {zero_division_policy!r}")
    if not y_true or not y_pred:
        raise ValueError("y_true and y_pred must be non-empty")
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"mismatched lengths: y_true={len(y_true)}, y_pred={len(y_pred)}"
        )

    tp = fn = fp = tn = 0
    for t, p in zip(y_true, y_pred):
        if isinstance(t, bool) or isinstance(p, bool) or t not in (0, 1) or p not in (0, 1):
            raise ValueError(f"labels must be binary (0 or 1), got true={t!r}, pred={p!r}")
        if t == 1 and p == 1:
            tp += 1
        elif t == 1 and p == 0:
            fn += 1
        elif t == 0 and p == 1:
            fp += 1
        else:
            tn += 1

    precision_denom = tp + fp
    recall_denom = tp + fn

    if precision_denom == 0:
        if zero_division_policy == "raise":
            raise ZeroDivisionError("precision denominator TP + FP is 0")
        precision = 0.0
    else:
        precision = tp / precision_denom

    if recall_denom == 0:
        if zero_division_policy == "raise":
            raise ZeroDivisionError("recall denominator TP + FN is 0")
        recall = 0.0
    else:
        recall = tp / recall_denom

    return {
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "zero_division_policy": zero_division_policy,
    }


def run_applied_assessment_checks() -> Dict[str, object]:
    """Execute the three scenario assessment checks and return their factual outputs."""
    q1_predict = evaluate_binary_classification([1, 1, 0, 0], [1, 0, 1, 0])

    # Q2: Swapping y_true and y_pred swaps FP and FN (and thus precision and recall)
    y_true_imb = [1, 1, 1, 0]
    y_pred_imb = [1, 0, 0, 0]
    q2_correct_order = evaluate_binary_classification(y_true_imb, y_pred_imb)
    q2_swapped_order = evaluate_binary_classification(y_pred_imb, y_true_imb)

    # Q3: Boundary policy when no positive predictions are made
    q3_zero_pred = evaluate_binary_classification([1, 1, 0, 0], [0, 0, 0, 0])

    return {
        "q1_predict_output": q1_predict,
        "q2_diagnose_label_order": {
            "correct_order": q2_correct_order,
            "swapped_order": q2_swapped_order,
        },
        "q3_boundary_zero_predictions": q3_zero_pred,
    }


if __name__ == "__main__":
    print(json.dumps(run_applied_assessment_checks(), indent=2))
