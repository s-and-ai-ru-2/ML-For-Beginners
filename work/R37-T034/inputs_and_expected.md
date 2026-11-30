# R37-T034 evidence: inputs and expected results
Tokenizer: whitespace split (teaching approximation, not a model tokenizer).
| Input | Expected |
|---|---|
| "one two three four", budget 3 | retained [one,two,three], removed_count 1, truncated |
| "", budget 3 | retained [], removed_count 0 |
| "one two three", budget 3 | not truncated |
| "one two", budget 0 | retained [], removed_count 2 |
| "one two", budget -1 | ValueError |
| broken truncation (token lost) | exit code 1 |
Actual results: see actual_output.txt and unittest.txt.
