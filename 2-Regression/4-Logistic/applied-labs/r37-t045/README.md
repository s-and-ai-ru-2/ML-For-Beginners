# R37-T045: Classification Evaluation — Offline Service Adapter

**Extends:** [2-Regression/4-Logistic/README.md](../../README.md)

## Overview

This applied lab computes a confusion matrix, precision and recall for a binary
classifier using fixed predicted and true labels. The external dependency (an
evaluation service) is behind a callable interface, and a deterministic local
adapter is supplied.

> **⚠️ Mock limitations:** This local adapter does NOT establish:
> - Real model inference behavior (latency, non-determinism, confidence scores)
> - Distribution shift between training and evaluation data
> - Multi-class or multi-label classification
> - Threshold tuning effects on precision/recall trade-off
> - Probabilistic calibration of model outputs

## How it relates to the lesson

The Logistic Regression lesson teaches binary classification — predicting
categories from features. This lab implements the **evaluation** side:
computing the confusion matrix and derived metrics (precision, recall) to
assess classifier quality.

## Zero-Denominator Policy

| Situation | Metric | Value | Reason |
|-----------|--------|-------|--------|
| No positive predictions (TP + FP = 0) | Precision | **0** | Cannot divide by zero; conservative default |
| No actual positives (TP + FN = 0) | Recall | **0** | Cannot divide by zero; conservative default |

## Worked Example

```
y_true = [1, 1, 0, 0]
y_pred = [1, 0, 1, 0]

Confusion matrix: TP=1, FN=1, FP=1, TN=1
Precision = TP / (TP + FP) = 1/2 = 0.5
Recall    = TP / (TP + FN) = 1/2 = 0.5
```

## Invocation

```bash
cd 2-Regression/4-Logistic/applied-labs/r37-t045
python3 example.py
```

## Running tests

```bash
python3 -m unittest discover -s 2-Regression/4-Logistic/applied-labs/r37-t045 -p "test_*.py"
```

## Prerequisites

- Python 3 standard library only. No external packages required.
