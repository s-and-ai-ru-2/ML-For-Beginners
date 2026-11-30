# R37-T032 evidence: inputs and expected results
Inputs are the 11 rows of FIXTURE in example.py (smallest valid, boundary, invalid).
| Input | Expected |
|---|---|
| [1,1,0,0] vs [1,0,1,0] | TP=1 FP=1 FN=1 TN=1, precision=0.50, recall=0.50 |
| [1,1,0,0] vs [0,0,0,0] | precision=0.00 (TP+FP=0 boundary) |
| [1] vs [1] | precision=1.00, recall=1.00 (smallest valid) |
| [], length mismatch, label 2, boolean | ValueError |
| planted wrong fixture row | exit code 1 |
Actual results: see actual_output.txt and unittest.txt.
