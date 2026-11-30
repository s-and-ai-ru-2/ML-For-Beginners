| Input | Expected | Actual |
|---|---|---|
| add(2,3) | ok, result 5 | matches (see pass_output.txt) |
| multiply(2,3) | ok, result 6 | matches |
| unknown tool "delete" | error unknown_tool | matches |
| add with a="2" (string) | error invalid_arguments | matches |
| failed call | no tool executed | matches (spy list empty) |
