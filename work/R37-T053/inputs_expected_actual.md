| Input | Expected (train, val, test) | Actual |
|---|---|---|
| 10 ordered observations | 6, 2, 2 | matches (see pass_output.txt) |
| 10 shuffled observations | same as ordered | matches |
| duplicate timestamps | ValueError | matches |
| 5 / 20 / 3 / 1 observations | 3,1,1 / 12,4,4 / 1,1,1 / 0,0,1 | matches |
| direct vs independent method, n = 0..50 | identical output | matches |
