# Verification Evidence — R37-T041

- **Tool versions:** `Python 3.14.7`
- **Inputs:** text="one two three four", budget=3; text="", budget=5; text="hello", budget=-1; text="hello world", budget=0; text="a b c", budget=3
- **Expected:** Retains ['one', 'two', 'three'], removed=1 for budget=3; empty retains []; negative budget raises ValueError.
- **Command:** `python3 -m unittest discover -s 6-NLP/3-Translation-Sentiment/applied-labs/r37-t041 -p "test_*.py" -v`

## Actual Example Output

```
Input:           'one two three four'
Budget:          3
Retained tokens: ['one', 'two', 'three']
Removed count:   1
Within budget:   False

NOTE: This tokenizer is a teaching approximation (whitespace split),
      not the model's real tokenizer.
```

## Actual Test Output

```
test_budget_3_with_four_tokens (test_example.TestTokenBudgetPreflight.test_budget_3_with_four_tokens)
Boundary: budget is exactly one less than the total token count. ... ok
test_budget_equals_token_count (test_example.TestTokenBudgetPreflight.test_budget_equals_token_count)
Boundary: budget exactly equals the number of tokens. ... ok
test_budget_exceeds_token_count (test_example.TestTokenBudgetPreflight.test_budget_exceeds_token_count)
Budget larger than the token count: all tokens retained, no truncation. ... ok
test_budget_zero (test_example.TestTokenBudgetPreflight.test_budget_zero)
Boundary: budget=0 means retain nothing. ... ok
test_deliberate_wrong_result_fails (test_example.TestTokenBudgetPreflight.test_deliberate_wrong_result_fails)
Verify that a deliberate wrong expected result makes the test fail. ... ok
test_empty_input_retains_none (test_example.TestTokenBudgetPreflight.test_empty_input_retains_none)
Smallest valid input: empty string has zero tokens. ... ok
test_negative_budget_rejected (test_example.TestTokenBudgetPreflight.test_negative_budget_rejected)
Invalid case: a negative budget must raise ValueError. ... ok
test_single_token_budget_1 (test_example.TestTokenBudgetPreflight.test_single_token_budget_1)
Smallest non-trivial case: 1 token with budget=1. Exact fit. ... ok
test_whitespace_only_input (test_example.TestTokenBudgetPreflight.test_whitespace_only_input)
Edge case: input with only whitespace produces zero tokens. ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.000s

OK
```
