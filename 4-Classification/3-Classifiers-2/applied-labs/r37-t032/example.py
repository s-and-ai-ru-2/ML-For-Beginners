"""R37-T032: binary confusion matrix, precision and recall - boundary cases.

Pure Python, no third-party packages. Labels are fixed local fixtures, not
output from a trained model.

Contract
--------
* Arguments are always (y_true, y_pred). Positive class = 1, negative = 0.
* precision = TP / (TP + FP); recall = TP / (TP + FN)
* Boundary decision (zero-denominator policy): a metric whose denominator is
  exactly 0 is reported as 0.0. A denominator of 1 or more always uses the
  normal formula, so the smallest non-zero case ([1], [1]) gives 1.0.
* Invalid input raises ValueError: empty lists, different lengths, or any
  label other than 0 or 1 (including True/False and 1.0, which are rejected
  so that label types stay explicit).

The FIXTURE table below lists the smallest valid, boundary and invalid
cases. `python3 example.py` checks every row and exits non-zero if any row
disagrees with its expected result.
"""

import sys

POSITIVE, NEGATIVE = 1, 0

# (kind, name, y_true, y_pred, expected)
# expected is (TP, FP, FN, TN, precision, recall) or "ValueError".
FIXTURE = [
    ("valid", "smallest valid: one true positive", [1], [1], (1, 0, 0, 0, 1.0, 1.0)),
    ("valid", "smallest valid: one true negative", [0], [0], (0, 0, 0, 1, 0.0, 0.0)),
    ("valid", "worked case", [1, 1, 0, 0], [1, 0, 1, 0], (1, 1, 1, 1, 0.5, 0.5)),
    ("boundary", "no positive predictions (TP+FP=0)", [1, 1, 0, 0], [0, 0, 0, 0], (0, 0, 2, 2, 0.0, 0.0)),
    ("boundary", "no actual positives (TP+FN=0)", [0, 0, 0, 0], [1, 0, 1, 0], (0, 2, 0, 2, 0.0, 0.0)),
    ("boundary", "one positive prediction, wrong (TP+FP=1)", [0, 1], [1, 0], (0, 1, 1, 0, 0.0, 0.0)),
    ("boundary", "one positive prediction, right (TP+FP=1)", [1, 0], [1, 0], (1, 0, 0, 1, 1.0, 1.0)),
    ("invalid", "empty input", [], [], "ValueError"),
    ("invalid", "length mismatch", [1, 0], [1], "ValueError"),
    ("invalid", "label outside {0,1}", [1, 2], [1, 0], "ValueError"),
    ("invalid", "boolean label", [True, False], [1, 0], "ValueError"),
]


def _validate(y_true, y_pred):
    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError("labels must not be empty")
    if len(y_true) != len(y_pred):
        raise ValueError(f"length mismatch: {len(y_true)} != {len(y_pred)}")
    for name, labels in (("y_true", y_true), ("y_pred", y_pred)):
        for v in labels:
            if type(v) is not int or v not in (POSITIVE, NEGATIVE):
                raise ValueError(f"{name} must contain only int 0 or 1, got {v!r}")


def confusion_matrix(y_true, y_pred):
    """Return (TP, FP, FN, TN)."""
    _validate(y_true, y_pred)
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    tn = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 0)
    return tp, fp, fn, tn


def ratio(numerator, denominator):
    """Boundary decision: denominator == 0 -> 0.0, otherwise a normal division."""
    if denominator == 0:
        return 0.0
    return numerator / denominator


def evaluate(y_true, y_pred):
    tp, fp, fn, tn = confusion_matrix(y_true, y_pred)
    return tp, fp, fn, tn, ratio(tp, tp + fp), ratio(tp, tp + fn)


def check_fixture(evaluate_fn=evaluate, fixture=FIXTURE):
    """Return a list of (name, expected, actual) rows that disagree."""
    failures = []
    for kind, name, yt, yp, expected in fixture:
        try:
            actual = evaluate_fn(yt, yp)
        except ValueError:
            actual = "ValueError"
        if actual != expected:
            failures.append((name, expected, actual))
    return failures


def main():
    for kind, name, yt, yp, expected in FIXTURE:
        try:
            tp, fp, fn, tn, p, r = evaluate(yt, yp)
            result = f"TP={tp} FP={fp} FN={fn} TN={tn} precision={p:.2f} recall={r:.2f}"
        except ValueError as exc:
            result = f"rejected: {exc}"
        print(f"[{kind:8}] {name}: y_true={yt} y_pred={yp} -> {result}")
    failures = check_fixture()
    if failures:
        for name, expected, actual in failures:
            print(f"FAIL {name}: expected {expected}, got {actual}", file=sys.stderr)
        return 1
    print(f"OK: {len(FIXTURE)} fixture rows match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
