| Input | Expected | Actual |
|---|---|---|
| read with valid path | allowed | matches (see pass_output.txt) |
| delete tool | rejected, unknown_tool | matches |
| read with no path | rejected, missing_argument | matches |
| rejected actions | never reach executor | matches (spy list) |
| levels 1/2/3 (correct, bad executed, checks) | (3,3,6) (4,2,11) (6,0,15) | matches |
