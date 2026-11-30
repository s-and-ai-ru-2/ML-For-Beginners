# R37-T035 evidence: inputs and expected results
Adapter: local_squared_euclidean (deterministic local MOCK, no network).
| Input | Expected |
|---|---|
| centroids (0,0),(4,0); points (1,0),(3,0),(2,0) | 0, 1, 0 ((2,0) tie -> first centroid) |
| (1,0,0), (1,) | ValueError (not 2D) |
| service raising ConnectionError | ServiceError |
| service returning -1 / NaN / inf / non-number | ServiceError |
| planted wrong expectation | exit code 1 |
Actual results: see actual_output.txt and unittest.txt.
