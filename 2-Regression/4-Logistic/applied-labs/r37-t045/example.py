"""
R37-T045: Classification evaluation — offline service adapter.

Extends 2-Regression/4-Logistic/README.md.

Compute a confusion matrix, precision and recall for a binary classifier using
fixed predicted and true labels. The zero-denominator policy is explicit:
precision=0 when there are no positive predictions.

The external dependency (a classification evaluator) is behind a callable
interface, and a deterministic local adapter is supplied. This demonstrates the
adapter pattern for offline testing.

**What this mock does NOT establish:**
- Real model inference behavior (latency, non-determinism, confidence scores)
- Distribution shift between training and evaluation data
- Multi-class or multi-label classification
- Threshold tuning effects on precision/recall trade-off
- Probabilistic calibration of model outputs
"""


class ClassificationEvaluator:
    """
    Callable interface for binary classification evaluation.

    This is the abstract contract that both real services and local adapters
    implement. Real services might call a remote ML platform; this local
    adapter computes metrics deterministically from fixed labels.
    """

    def evaluate(self, y_true: list, y_pred: list) -> dict:
        """
        Evaluate binary classification predictions.

        Args:
            y_true: Ground-truth binary labels (0 or 1).
            y_pred: Predicted binary labels (0 or 1).

        Returns:
            A dict with keys: tp, fn, fp, tn, precision, recall.

        Raises:
            ValueError: If inputs have different lengths or contain
                        non-binary values.
        """
        raise NotImplementedError


class LocalEvaluator(ClassificationEvaluator):
    """
    Deterministic local adapter for binary classification evaluation.

    Zero-denominator policy:
        - precision = 0 when there are no positive predictions (TP + FP = 0)
        - recall = 0 when there are no actual positives (TP + FN = 0)
    """

    def evaluate(self, y_true: list, y_pred: list) -> dict:
        if len(y_true) != len(y_pred):
            raise ValueError(
                f"Length mismatch: y_true has {len(y_true)}, "
                f"y_pred has {len(y_pred)}"
            )

        valid = {0, 1}
        for i, (t, p) in enumerate(zip(y_true, y_pred)):
            if t not in valid or p not in valid:
                raise ValueError(
                    f"Non-binary value at index {i}: "
                    f"y_true={t!r}, y_pred={p!r}"
                )

        tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
        tn = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 0)

        # Zero-denominator policy (documented):
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0

        return {
            "tp": tp,
            "fn": fn,
            "fp": fp,
            "tn": tn,
            "precision": precision,
            "recall": recall,
        }


def run_evaluation(evaluator: ClassificationEvaluator,
                   y_true: list, y_pred: list) -> dict:
    """
    Run evaluation through the evaluator interface.

    This function accepts any ClassificationEvaluator — the local adapter
    for testing, or a real-service adapter in production.
    """
    return evaluator.evaluate(y_true, y_pred)


if __name__ == "__main__":
    evaluator = LocalEvaluator()

    print("=== Binary classification evaluation (local adapter) ===")
    print()

    # Core example
    y_true = [1, 1, 0, 0]
    y_pred = [1, 0, 1, 0]
    result = run_evaluation(evaluator, y_true, y_pred)
    print(f"y_true = {y_true}")
    print(f"y_pred = {y_pred}")
    print(f"TP={result['tp']}, FN={result['fn']}, FP={result['fp']}, TN={result['tn']}")
    print(f"Precision = {result['precision']}")
    print(f"Recall    = {result['recall']}")
    print()

    # Zero-denominator case
    y_true_2 = [0, 0, 0]
    y_pred_2 = [0, 0, 0]
    result_2 = run_evaluation(evaluator, y_true_2, y_pred_2)
    print(f"No positive predictions: y_true={y_true_2}, y_pred={y_pred_2}")
    print(f"Precision = {result_2['precision']} (zero-denominator policy: 0)")
    print(f"Recall    = {result_2['recall']} (zero-denominator policy: 0)")
    print()

    print("MOCK LIMITATIONS: This local adapter does not establish:")
    print("  - Real model inference behavior (latency, non-determinism)")
    print("  - Distribution shift between train/eval data")
    print("  - Multi-class classification")
    print("  - Threshold tuning effects on precision/recall")
    print("  - Probabilistic calibration of model outputs")
