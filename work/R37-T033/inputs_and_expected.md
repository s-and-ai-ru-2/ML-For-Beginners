# R37-T033 evidence: inputs and expected results
Centroids (0,0),(4,0).
| Input | Expected |
|---|---|
| (1,0),(3,0),(2,0) | 0, 1, 0 ((2,0) tie -> first centroid) |
| (2,5) | 0 (on bisector, tie) |
| (2.001,0) | 1 |
| (1,0,0), (1,) | ValueError (not 2D) |
| direct vs bisector vs table | all agree |
| planted wrong table entry | exit code 1 |
Actual results: see actual_output.txt and unittest.txt.
