# R37-T031 evidence: inputs and expected results
| Input | Expected |
|---|---|
| y_true=[1,1,0,0], y_pred=[1,0,1,0] | TP=1 FN=1 FP=1 TN=1, precision=0.50, recall=0.50 |
| y_true=[1,1,0,0], y_pred=[0,0,0,0] | precision=0.00 (zero-denominator policy), recall=0.00 |
| --expect-precision 0.9 on the worked case | exit code 1 (deliberate wrong result) |
| y_true=1,1,0 / y_pred=1,0 | exit code 2 (invalid input) |
Actual results: see actual_output.txt and unittest.txt.
