# R37-T032: Classification evaluation (boundary cases)

A small, local example for the [Cuisine classifiers 2](../../README.md) lesson. It computes a **confusion matrix**, **precision** and **recall** for a binary classifier from fixed labels. Most of the attention goes to the **smallest valid**, **boundary** and **invalid** inputs.

**Prerequisites:** Python 3.8+ only. No extra packages, no dataset, no model download, no GPU or network.

> **Note:** No model is trained here. Every `y_pred` is a hand-written fixture that stands in for a classifier's output. The numbers show how the metrics behave at their edges. They say nothing about how well the lesson's SVC, KNN or ensemble models perform.

## How this connects to the lesson

The lesson trains several classifiers and reads their `classification_report`. That report is built from per-class precision and recall. This lab shows where those numbers come from for one class, and what happens at the edges:

- **Label order:** `(y_true, y_pred)`, with positive class `1`.
- **Denominators:** `TP + FP` for precision and `TP + FN` for recall.
- **Class balance:** a class that the model never predicts has `TP + FP = 0`.

## The boundary decision

| Denominator | Result |
|---|---|
| `0` (e.g. the model never predicts the positive class) | metric = **0.0** |
| `1` or more | normal formula: `TP / denominator` |

The cut-off is exactly 0. The smallest denominator that uses the formula is 1, so `([1], [1])` gives precision 1.0 and `([0,1], [1,0])` gives precision 0.0. scikit-learn's `zero_division` parameter makes the same choice configurable. This lab fixes it at 0.

## Fixture

| Kind | Case | y_true | y_pred | TP FP FN TN | Precision | Recall |
|---|---|---|---|---|---|---|
| valid | smallest: one true positive | `[1]` | `[1]` | 1 0 0 0 | 1.0 | 1.0 |
| valid | smallest: one true negative | `[0]` | `[0]` | 0 0 0 1 | 0.0 | 0.0 |
| valid | worked case | `[1,1,0,0]` | `[1,0,1,0]` | 1 1 1 1 | 0.5 | 0.5 |
| boundary | no positive predictions | `[1,1,0,0]` | `[0,0,0,0]` | 0 0 2 2 | **0.0** | 0.0 |
| boundary | no actual positives | `[0,0,0,0]` | `[1,0,1,0]` | 0 2 0 2 | 0.0 | **0.0** |
| boundary | one positive prediction, wrong | `[0,1]` | `[1,0]` | 0 1 1 0 | 0.0 | 0.0 |
| boundary | one positive prediction, right | `[1,0]` | `[1,0]` | 1 0 0 1 | 1.0 | 1.0 |
| invalid | empty | `[]` | `[]` | `ValueError` | | |
| invalid | length mismatch | `[1,0]` | `[1]` | `ValueError` | | |
| invalid | label 2 | `[1,2]` | `[1,0]` | `ValueError` | | |
| invalid | boolean label | `[True,False]` | `[1,0]` | `ValueError` | | |

## Run it

From the repository root:

```bash
python3 4-Classification/3-Classifiers-2/applied-labs/r37-t032/example.py
```

The script prints each row and ends with `OK: 11 fixture rows match` (exit code 0). If any row disagrees, it prints `FAIL ...` and exits with code 1.

## Tests

```bash
python3 -m unittest discover -s 4-Classification/3-Classifiers-2/applied-labs/r37-t032 -p "test_*.py" -v
```

The tests check every fixture row and the exact boundary between 0 and 1. They also confirm that deliberately wrong versions are caught: a zero-division policy of 1.0, swapped FP/FN, and missing validation. Finally, a row planted with a wrong expected value makes the script exit non-zero in a fresh process.

## Where the simplifications stop

- **Binary only.** The lesson's cuisine problem has 5 classes, where each class gets its own one-vs-rest precision and recall, and these are then averaged.
- **No probabilities or thresholds**, so there is no ROC or precision–recall curve.
- **The zero-division value is a policy, not a fact.** Other tools may report `nan`, report 1.0, or raise a warning.
