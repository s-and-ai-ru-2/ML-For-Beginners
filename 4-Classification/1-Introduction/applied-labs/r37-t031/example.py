"""R37-T031: confusion matrix, precision and recall for a binary classifier.

Pure Python, no third-party packages. Labels are fixed local lists (no model
is trained or downloaded); this only shows how the evaluation numbers are
computed from labels you already have.

Conventions
-----------
* Label order: the positive class is 1, the negative class is 0.
  Arguments are always (y_true, y_pred) - swapping them swaps FP and FN,
  which swaps precision and recall.
* Zero-denominator policy: if a denominator is 0, the metric is 0.0.
    - precision = TP / (TP + FP)  -> 0.0 when the model predicts no positives
    - recall    = TP / (TP + FN)  -> 0.0 when there are no actual positives
  (This matches scikit-learn's default `zero_division="warn"` value of 0,
  but here it is a deliberate, documented choice rather than a warning.)

Usage
-----
    python3 example.py                                  # worked cases
    python3 example.py --y-true 1,1,0,0 --y-pred 1,0,1,0 \
        --expect-precision 0.5 --expect-recall 0.5      # check a result

Exit codes: 0 = OK, 1 = result differs from --expect-*, 2 = invalid input.
"""

import argparse
import sys

POSITIVE = 1
NEGATIVE = 0


def _validate(y_true, y_pred):
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"y_true and y_pred must have the same length "
            f"({len(y_true)} != {len(y_pred)})"
        )
    if len(y_true) == 0:
        raise ValueError("y_true and y_pred must not be empty")
    for name, labels in (("y_true", y_true), ("y_pred", y_pred)):
        bad = [v for v in labels if v not in (POSITIVE, NEGATIVE)]
        if bad:
            raise ValueError(f"{name} must contain only 0 and 1, got {bad[0]!r}")


def confusion_matrix(y_true, y_pred):
    """Return a dict with TP, FP, FN, TN counts (positive class = 1)."""
    _validate(y_true, y_pred)
    counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
    for t, p in zip(y_true, y_pred):
        if t == POSITIVE and p == POSITIVE:
            counts["TP"] += 1
        elif t == NEGATIVE and p == POSITIVE:
            counts["FP"] += 1
        elif t == POSITIVE and p == NEGATIVE:
            counts["FN"] += 1
        else:
            counts["TN"] += 1
    return counts


def _safe_divide(numerator, denominator):
    # Zero-denominator policy: report 0.0 instead of raising.
    return numerator / denominator if denominator else 0.0


def precision(y_true, y_pred):
    cm = confusion_matrix(y_true, y_pred)
    return _safe_divide(cm["TP"], cm["TP"] + cm["FP"])


def recall(y_true, y_pred):
    cm = confusion_matrix(y_true, y_pred)
    return _safe_divide(cm["TP"], cm["TP"] + cm["FN"])


def report(y_true, y_pred):
    cm = confusion_matrix(y_true, y_pred)
    return (
        f"y_true={list(y_true)} y_pred={list(y_pred)}\n"
        f"  TP={cm['TP']} FN={cm['FN']} FP={cm['FP']} TN={cm['TN']}\n"
        f"  precision={precision(y_true, y_pred):.2f} "
        f"recall={recall(y_true, y_pred):.2f}"
    )


def _parse_labels(text):
    try:
        return [int(x) for x in text.split(",") if x.strip() != ""]
    except ValueError:
        raise ValueError(f"labels must be comma-separated 0/1 values, got {text!r}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--y-true", help="comma-separated labels, e.g. 1,1,0,0")
    parser.add_argument("--y-pred", help="comma-separated labels, e.g. 1,0,1,0")
    parser.add_argument("--expect-precision", type=float)
    parser.add_argument("--expect-recall", type=float)
    args = parser.parse_args(argv)

    if args.y_true is None and args.y_pred is None:
        cases = [
            ("Worked case", [1, 1, 0, 0], [1, 0, 1, 0]),
            ("No positive predictions", [1, 1, 0, 0], [0, 0, 0, 0]),
        ]
        for title, yt, yp in cases:
            print(f"{title}:")
            print(report(yt, yp))
        return 0

    try:
        if args.y_true is None or args.y_pred is None:
            raise ValueError("--y-true and --y-pred must be given together")
        yt, yp = _parse_labels(args.y_true), _parse_labels(args.y_pred)
        print(report(yt, yp))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    failed = False
    for name, expected, actual in (
        ("precision", args.expect_precision, precision(yt, yp)),
        ("recall", args.expect_recall, recall(yt, yp)),
    ):
        if expected is not None and abs(expected - actual) > 1e-9:
            print(f"FAIL: expected {name}={expected}, got {actual}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
