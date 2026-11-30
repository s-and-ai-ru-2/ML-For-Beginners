# Classification Evaluation: Failure and Recovery (`R37-T058`)

This lab extends [Cuisine classifiers 1](../../README.md) with a deterministic binary classification evaluation example implemented using only the Python 3 standard library.

> **Important limitation:** This example evaluates fixed local `0`/`1` label lists (`y_true`, `y_pred`) to demonstrate confusion-matrix arithmetic, an explicit zero-denominator policy, and error recovery. It does **not** train a scikit-learn classifier, load `cleaned_cuisines.csv`, or evaluate multiclass cuisine predictions.

## Zero-Denominator Policy

- **Precision** $= \text{TP} / (\text{TP} + \text{FP})$: returns `0.0` when $\text{TP} + \text{FP} = 0$ (no positive predictions).
- **Recall** $= \text{TP} / (\text{TP} + \text{FN})$: returns `0.0` when $\text{TP} + \text{FN} = 0$ (no actual positives).

## Worked Fixture: Normal, Invalid/Missing-Data Failure, and Recovery

Running `python3 4-Classification/2-Classifiers-1/applied-labs/r37-t058/example.py` evaluates three batches in sequence:

1. **`baseline_balanced`** (`y_true=[1, 1, 0, 0]`, `y_pred=[1, 0, 1, 0]`):
   - `TP=1`, `FN=1`, `FP=1`, `TN=1`, `precision=0.5`, `recall=0.5`
2. **`invalid_missing_data`** (`y_true=[1, None, 0]`, `y_pred=[1, 0, 0]`):
   - Rejected with `ValueError: invalid label at index 1: expected 0 or 1, got y_true=None, y_pred=0`.
   - `evaluate_batch_with_recovery()` records the structured error and continues without crashing.
3. **`recovery_no_positive_predictions`** (`y_true=[1, 0, 0]`, `y_pred=[0, 0, 0]`):
   - Recovers on the next valid input and reports `TP=0`, `FN=1`, `FP=0`, `TN=2`, `precision=0.0`, `recall=0.0` under the zero-denominator policy.

## How to Run

From the repository root:

```bash
python3 4-Classification/2-Classifiers-1/applied-labs/r37-t058/example.py
```

Run the unit and regression tests:

```bash
python3 -m unittest discover -s 4-Classification/2-Classifiers-1/applied-labs/r37-t058 -p "test_*.py"
```
