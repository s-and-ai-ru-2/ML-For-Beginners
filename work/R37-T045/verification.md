# Verification Evidence — R37-T045

- **Tool versions:** `Python 3.14.7`
- **Inputs:** y_true=[1,1,0,0], y_pred=[1,0,1,0]; y_true=[1,0], y_pred=[0,0] (no positive predictions).
- **Expected:** TP=1, FN=1, FP=1, TN=1, precision=0.5, recall=0.5; no positive predictions -> precision=0.
- **Command:** `python3 -m unittest discover -s 2-Regression/4-Logistic/applied-labs/r37-t045 -p "test_*.py" -v`

## Actual Example Output

```
=== Binary classification evaluation (local adapter) ===

y_true = [1, 1, 0, 0]
y_pred = [1, 0, 1, 0]
TP=1, FN=1, FP=1, TN=1
Precision = 0.5
Recall    = 0.5

No positive predictions: y_true=[0, 0, 0], y_pred=[0, 0, 0]
Precision = 0 (zero-denominator policy: 0)
Recall    = 0 (zero-denominator policy: 0)

MOCK LIMITATIONS: This local adapter does not establish:
  - Real model inference behavior (latency, non-determinism)
  - Distribution shift between train/eval data
  - Multi-class classification
  - Threshold tuning effects on precision/recall
  - Probabilistic calibration of model outputs
```

## Actual Test Output

```
test_custom_adapter (test_example.TestAdapterPattern.test_custom_adapter)
A custom adapter can be substituted. ... ok
test_local_evaluator_is_classification_evaluator (test_example.TestAdapterPattern.test_local_evaluator_is_classification_evaluator)
LocalEvaluator is a ClassificationEvaluator. ... ok
test_run_evaluation_uses_interface (test_example.TestAdapterPattern.test_run_evaluation_uses_interface)
run_evaluation works through the evaluator interface. ... ok
test_wrong_precision_would_fail (test_example.TestDeliberateFailure.test_wrong_precision_would_fail)
If precision were computed as 0.75 instead of 0.5, this test ... ok
test_all_wrong (test_example.TestLocalEvaluator.test_all_wrong)
All predictions wrong. ... ok
test_core_specification (test_example.TestLocalEvaluator.test_core_specification)
y_true=[1,1,0,0], y_pred=[1,0,1,0] gives ... ok
test_empty_inputs (test_example.TestLocalEvaluator.test_empty_inputs)
Empty inputs: no predictions, all zero. ... ok
test_length_mismatch_rejected (test_example.TestLocalEvaluator.test_length_mismatch_rejected)
Different-length inputs raise ValueError. ... ok
test_no_actual_positives_recall_zero (test_example.TestLocalEvaluator.test_no_actual_positives_recall_zero)
Zero-denominator policy: no actual positives → recall=0. ... ok
test_no_positive_predictions_precision_zero (test_example.TestLocalEvaluator.test_no_positive_predictions_precision_zero)
Zero-denominator policy: no positive predictions → precision=0. ... ok
test_non_binary_rejected (test_example.TestLocalEvaluator.test_non_binary_rejected)
Non-binary values raise ValueError. ... ok
test_perfect_classifier (test_example.TestLocalEvaluator.test_perfect_classifier)
All predictions correct → precision=1.0, recall=1.0. ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.000s

OK
```
