# R37-T037: Confusion matrix, precision and recall (worked example)

Part of [Introduction to classification](../../README.md). Python 3 standard
library only; no model, download, GPU, or paid service.

## Run
    python3 4-Classification/1-Introduction/applied-labs/r37-t037/example.py
    python3 -m unittest discover -s 4-Classification/1-Introduction/applied-labs/r37-t037 -p "test_*.py"

## Worked input -> output
Fixture (true labels first, predicted second; positive class = 1):

| i | y_true | y_pred | outcome |
|---|--------|--------|---------|
| 0 | 1 | 1 | TP |
| 1 | 1 | 0 | FN |
| 2 | 0 | 1 | FP |
| 3 | 0 | 0 | TN |

TP=1, FN=1, FP=1, TN=1
precision = TP/(TP+FP) = 1/2 = 0.5
recall    = TP/(TP+FN) = 1/2 = 0.5

Expected output:

    y_true=[1, 1, 0, 0]
    y_pred=[1, 0, 1, 0]
    TP=1 FN=1 FP=1 TN=1
    precision=0.5 recall=0.5

## Zero-denominator policy
- No positive predictions (TP+FP = 0): precision = 0.0
- No actual positives (TP+FN = 0): recall = 0.0

0/0 is mathematically undefined; returning 0.0 is a documented convention
(scikit-learn offers the same choice via `zero_division`; this lab fixes it
to 0), not a claim that the classifier is "bad" or "good". Another policy
(e.g. NaN or 1.0) is valid if stated.

## Scope and limitations
- Fixed hand-written labels (a simulation): no trained model, no real data,
  so nothing here says how any real classifier performs.
- Binary only; labels must be 0/1. The lesson's cuisine task is multiclass,
  which needs per-class or averaged metrics (not covered).
- Four samples are far too few for statistical conclusions.
- Not tested against real hardware or cloud services; none are used.
