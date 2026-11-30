"""R37-T037: confusion matrix, precision and recall for a binary classifier.

Local, deterministic, standard library only. Labels are fixed lists; no model
is trained and no data is downloaded.

Label order: evaluate(y_true, y_pred) -- TRUE labels first, PREDICTED second.
Positive class = 1.

Zero-denominator policy (documented, explicit):
  precision = TP / (TP + FP); if TP + FP == 0 (no positive predictions) -> 0.0
  recall    = TP / (TP + FN); if TP + FN == 0 (no actual positives)     -> 0.0
This is a convention, not a mathematical truth: 0/0 is undefined.
scikit-learn exposes the same choice through its zero_division parameter;
this lab fixes it to 0.
"""


def _validate(y_true, y_pred):
    if len(y_true) != len(y_pred):
        raise ValueError(
            f"length mismatch: y_true={len(y_true)}, y_pred={len(y_pred)}")
    if len(y_true) == 0:
        raise ValueError("empty input")
    for name, labels in (("y_true", y_true), ("y_pred", y_pred)):
        for v in labels:
            if isinstance(v, bool) or v not in (0, 1):
                raise ValueError(f"{name} must contain only 0 or 1, got {v!r}")


def confusion_counts(y_true, y_pred):
    """Return {'TP','FN','FP','TN'} with positive class = 1."""
    _validate(y_true, y_pred)
    tp = fn = fp = tn = 0
    for t, p in zip(y_true, y_pred):
        if t == 1 and p == 1:
            tp += 1
        elif t == 1 and p == 0:
            fn += 1
        elif t == 0 and p == 1:
            fp += 1
        else:
            tn += 1
    return {"TP": tp, "FN": fn, "FP": fp, "TN": tn}


def precision(tp, fp):
    denom = tp + fp
    return 0.0 if denom == 0 else tp / denom


def recall(tp, fn):
    denom = tp + fn
    return 0.0 if denom == 0 else tp / denom


def evaluate(y_true, y_pred):
    c = confusion_counts(y_true, y_pred)
    c["precision"] = precision(c["TP"], c["FP"])
    c["recall"] = recall(c["TP"], c["FN"])
    return c


def main():
    y_true = [1, 1, 0, 0]
    y_pred = [1, 0, 1, 0]
    r = evaluate(y_true, y_pred)
    print(f"y_true={y_true}")
    print(f"y_pred={y_pred}")
    print(f"TP={r['TP']} FN={r['FN']} FP={r['FP']} TN={r['TN']}")
    print(f"precision={r['precision']} recall={r['recall']}")


if __name__ == "__main__":
    main()
