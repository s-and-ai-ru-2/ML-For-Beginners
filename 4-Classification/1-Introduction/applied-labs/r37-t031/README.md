# R37-T031: Classification evaluation (runnable example)

A small, local example for the [Introduction to classification](../../README.md) lesson. It computes a **confusion matrix**, **precision** and **recall** for a binary classifier from fixed labels.

**Prerequisites:** Python 3.8+ only. No extra packages, no datasets, no model downloads, no GPU or network.

> **Note:** This example does not train or run a model. The `y_pred` lists are hand-written fixtures that stand in for a model's output. The numbers show how the metrics are calculated. They say nothing about how well any real model performs.

## How this connects to the lesson

The lesson builds a cuisine dataset and balances it before any classifier is trained. This lab covers the next question: once a classifier makes predictions, how do you measure them? It looks at three things the lesson relies on:

- **Label order.** Which argument holds the true labels and which holds the predictions.
- **Denominators.** What precision and recall are divided by, and what happens when that is 0.
- **Class balance.** Why a model that predicts "negative" for everything can look accurate and still have a recall of 0. The tests include this imbalanced case.

## Conventions

- **Positive class = 1, negative class = 0.** Arguments are always `(y_true, y_pred)`. If you swap them, FP and FN swap, and so do precision and recall.
- **Zero-denominator policy:** when a denominator is 0, the metric is reported as `0.0`.
  - `precision = TP / (TP + FP)`: 0.0 when the model predicts no positives
  - `recall = TP / (TP + FN)`: 0.0 when there are no actual positives

## Run it

From the repository root:

```bash
python3 4-Classification/1-Introduction/applied-labs/r37-t031/example.py
```

Expected output:

```
Worked case:
y_true=[1, 1, 0, 0] y_pred=[1, 0, 1, 0]
  TP=1 FN=1 FP=1 TN=1
  precision=0.50 recall=0.50
No positive predictions:
y_true=[1, 1, 0, 0] y_pred=[0, 0, 0, 0]
  TP=0 FN=2 FP=0 TN=2
  precision=0.00 recall=0.00
```

Check your own labels against an expected result. The script exits with `1` if the result doesn't match and `2` if the input is invalid:

```bash
python3 4-Classification/1-Introduction/applied-labs/r37-t031/example.py \
  --y-true 1,1,0,0 --y-pred 1,0,1,0 --expect-precision 0.5 --expect-recall 0.5
```

## Tests

```bash
python3 -m unittest discover -s 4-Classification/1-Introduction/applied-labs/r37-t031 -p "test_*.py" -v
```

The tests cover:

- **Normal cases:** the worked case, label order and an imbalanced example
- **Boundary cases:** no positive predictions, no actual positives, perfect predictions and a single sample
- **Failure cases:** mismatched lengths, empty input, labels other than 0/1, a non-zero exit code from the CLI, and a deliberately wrong precision function that the checks must catch

## Where the simplifications stop

- **Binary only.** The lesson's cuisine dataset has several classes. For that you would compute per-class (one-vs-rest) precision and recall and then average them (macro or weighted averaging). This example doesn't do that.
- **Hard 0/1 predictions only.** It has no probabilities, thresholds or ROC/AUC.
- **The zero-division policy is a choice.** Libraries such as scikit-learn let you set it (`zero_division=0`, `1`, or `nan`).
- **Precision and recall alone can hide class imbalance.** That is why the lesson balances the classes before training.
