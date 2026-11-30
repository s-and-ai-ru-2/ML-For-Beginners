| Input | Expected | Actual |
|---|---|---|
| "one two three four", budget 3 | retained [one,two,three], removed 1 | matches (see pass_output.txt) |
| "one two three", budget 3 | removed 0, not truncated | matches |
| "", budget 3 | retained [], removed 0 | matches |
| budget -1 | ValueError | matches |
