# Applied Lab R37-T049: Classification Evaluation & Scenario Assessment

## Connection to Lesson
This local example extends [Introduction to classification](../../README.md) by focusing on **predicted vs. true label order**, **precision/recall denominators**, and **class balance** on binary predictions.

## Prerequisite Tools & Scope Limitations
- **Prerequisite tools:** Python 3 standard library only (`json`, `unittest`) and a local checkout; no `pandas`, `imblearn`, network access, or `cuisines.csv` dataset is required.
- **Simulated inputs:** Evaluates **fixed synthetic binary label vectors** (`0` and `1`) rather than training a multiclass cuisine classifier or running SMOTE.
- **Explicit zero-denominator policy:** `zero_division_policy="return_zero"` returns `0.0` when `TP + FP == 0` or `TP + FN == 0`; `zero_division_policy="raise"` raises `ZeroDivisionError`.
- **Simplifications stop here:** Does not support multiclass confusion matrices, probability thresholds, or claims about real hardware, cloud services, or trained-model performance.

## Applied Scenario Assessment (3 Questions, Rationales & Executable Checks)

1. **Predict an output:** Given `y_true = [1, 1, 0, 0]` and `y_pred = [1, 0, 1, 0]`, what are `TP, FN, FP, TN, precision, recall`?
   - **Answer:** `TP=1, FN=1, FP=1, TN=1`, `precision = 1 / (1 + 1) = 0.5`, `recall = 1 / (1 + 1) = 0.5`.
   - **Rationale:** One positive is correctly predicted (`TP=1`), one is missed (`FN=1`), one negative is falsely flagged (`FP=1`), and one negative is correctly rejected (`TN=1`).
   - **Executable check:** `TestClassificationEvaluation.test_q1_predict_output_fixture`

2. **Diagnose a failure:** If `y_true=[1, 1, 1, 0]` and `y_pred=[1, 0, 0, 0]` are passed in swapped order `(y_pred, y_true)`, what breaks?
   - **Answer:** `FP` and `FN` swap (`FN=2, FP=0` becomes `FN=0, FP=2`), flipping `precision=1.0, recall=1/3` into `precision=1/3, recall=1.0`.
   - **Rationale:** In imbalanced data, mistaking missed positives (`FN`) for false alarms (`FP`) leads to the wrong remediation (e.g., raising a threshold when recall is actually failing).
   - **Executable check:** `TestClassificationEvaluation.test_q2_diagnose_swapped_label_order`

3. **Choose a boundary policy:** When `y_pred = [0, 0, 0, 0]` on `y_true = [1, 1, 0, 0]`, why return `precision = 0.0` under `zero_division_policy="return_zero"`?
   - **Answer:** Returning `0.0` prevents crashing evaluation pipelines on degenerate all-negative classifiers while avoiding the misleading `1.0` score for predicting zero positives.
   - **Rationale:** `TP + FP = 0` leaves precision undefined (`0/0`); an explicit policy (`return_zero` vs. `raise`) keeps the boundary behavior auditable.
   - **Executable check:** `TestClassificationEvaluation.test_q3_boundary_zero_positive_predictions_policy`

## Exact Invocation & Expected Output

```bash
python3 4-Classification/1-Introduction/applied-labs/r37-t049/example.py
```

Expected JSON output:

```json
{
  "q1_predict_output": {
    "tp": 1,
    "fn": 1,
    "fp": 1,
    "tn": 1,
    "precision": 0.5,
    "recall": 0.5,
    "zero_division_policy": "return_zero"
  },
  "q2_diagnose_label_order": {
    "correct_order": {
      "tp": 1,
      "fn": 2,
      "fp": 0,
      "tn": 1,
      "precision": 1.0,
      "recall": 0.3333333333333333,
      "zero_division_policy": "return_zero"
    },
    "swapped_order": {
      "tp": 1,
      "fn": 0,
      "fp": 2,
      "tn": 1,
      "precision": 0.3333333333333333,
      "recall": 1.0,
      "zero_division_policy": "return_zero"
    }
  },
  "q3_boundary_zero_predictions": {
    "tp": 0,
    "fn": 2,
    "fp": 0,
    "tn": 2,
    "precision": 0.0,
    "recall": 0.0,
    "zero_division_policy": "return_zero"
  }
}
```

Run unit tests:

```bash
python3 -m unittest discover -s 4-Classification/1-Introduction/applied-labs/r37-t049 -p "test_*.py"
```
