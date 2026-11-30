"""R37-T056: binary classification evaluation (confusion matrix, precision, recall).

Local teaching example. Pure Python standard library, no model, no network.

Contract (unchanged by the refactor):
    evaluate(y_true, y_pred) -> dict with keys tp, fn, fp, tn, precision, recall

Label convention: 1 = positive class, 0 = negative class.
Argument order: y_true first, y_pred second (swapping them swaps FP and FN).

Zero-denominator policy (documented, deliberate):
    precision = TP / (TP + FP); if TP + FP == 0 (no positive predictions) -> 0.0
    recall    = TP / (TP + FN); if TP + FN == 0 (no positive true labels) -> 0.0
"""

ZERO_DENOMINATOR_VALUE = 0.0


def evaluate_baseline(y_true, y_pred):
    """Baseline: everything inline in one function."""
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    tp = fn = fp = tn = 0
    for t, p in zip(y_true, y_pred):
        if t not in (0, 1) or p not in (0, 1):
            raise ValueError("labels must be 0 or 1")
        if t == 1 and p == 1:
            tp += 1
        elif t == 1 and p == 0:
            fn += 1
        elif t == 0 and p == 1:
            fp += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if (tp + fp) else ZERO_DENOMINATOR_VALUE
    recall = tp / (tp + fn) if (tp + fn) else ZERO_DENOMINATOR_VALUE
    return {"tp": tp, "fn": fn, "fp": fp, "tn": tn,
            "precision": precision, "recall": recall}


# ---- Refactor: extract one named responsibility (safe division policy) ----

def safe_ratio(numerator, denominator):
    """The single place where the zero-denominator policy lives."""
    return numerator / denominator if denominator else ZERO_DENOMINATOR_VALUE


def confusion_counts(y_true, y_pred):
    """Validate inputs and count TP, FN, FP, TN."""
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    tp = fn = fp = tn = 0
    for t, p in zip(y_true, y_pred):
        if t not in (0, 1) or p not in (0, 1):
            raise ValueError("labels must be 0 or 1")
        if t == 1 and p == 1:
            tp += 1
        elif t == 1 and p == 0:
            fn += 1
        elif t == 0 and p == 1:
            fp += 1
        else:
            tn += 1
    return tp, fn, fp, tn


def evaluate(y_true, y_pred):
    """Refactored version: same contract as evaluate_baseline."""
    tp, fn, fp, tn = confusion_counts(y_true, y_pred)
    return {"tp": tp, "fn": fn, "fp": fp, "tn": tn,
            "precision": safe_ratio(tp, tp + fp),
            "recall": safe_ratio(tp, tp + fn)}


if __name__ == "__main__":
    fixture_true = [1, 1, 0, 0]
    fixture_pred = [1, 0, 1, 0]
    print(evaluate(fixture_true, fixture_pred))
