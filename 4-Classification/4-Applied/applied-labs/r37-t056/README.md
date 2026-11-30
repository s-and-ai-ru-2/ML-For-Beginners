# R37-T056: confusion matrix, precision and recall (local example)

Companion to [Build a Cuisine Recommender Web App](../../README.md).

## What this is
A small, standard-library-only Python example that computes TP, FN, FP, TN,
precision and recall for a binary classifier from fixed label lists.

## How it relates to the lesson
The lesson ends with a deployed classifier. Before trusting any deployed
classifier you need to know how its predictions are scored. This example shows
that scoring step on tiny hand-written labels.

**Where the simplification stops:** it is binary (1 = positive, 0 = negative),
uses made-up labels, and says nothing about the lesson's ONNX model, real
cuisine data, class balance in that data, or any real model's performance.

## Run
```
python3 4-Classification/4-Applied/applied-labs/r37-t056/example.py
python3 -m unittest discover -s 4-Classification/4-Applied/applied-labs/r37-t056 -p "test_*.py"
```

## Fixture and expected output
`y_true=[1,1,0,0]`, `y_pred=[1,0,1,0]` prints:
```
{'tp': 1, 'fn': 1, 'fp': 1, 'tn': 1, 'precision': 0.5, 'recall': 0.5}
```

## Conventions
- Argument order is `y_true`, then `y_pred`. Swapping them swaps FP and FN.
- Zero-denominator policy: precision is 0.0 when there are no positive
  predictions; recall is 0.0 when there are no positive true labels. This is a
  documented choice, not the only valid one (some libraries warn or use NaN).

## Refactor
`evaluate_baseline` does everything inline. `evaluate` extracts
`confusion_counts` (validation and counting) and `safe_ratio` (the single home
of the zero-denominator policy). Tests prove both return identical results.

No hardware, cloud service or trained model is involved. Nothing here is a
simulation of one.
