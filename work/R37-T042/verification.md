# Verification Evidence — R37-T042

- **Tool versions:** `Python 3.14.7`
- **Inputs:** {"tool": "add", "a": 2, "b": 3}; {"tool": "multiply", "a": 2, "b": 3}; {"tool": "unknown", "a": 1, "b": 2}; {"tool": "add", "a": "x", "b": 3}
- **Expected:** add(2,3)->5; multiply(2,3)->6; unknown tool and string a return structured errors without executing another tool.
- **Command:** `python3 -m unittest discover -s 2-Regression/1-Tools/applied-labs/r37-t042 -p "test_*.py" -v`

## Actual Example Output

```
=== Approach 1: Direct dispatch ===
  Input:  {"tool": "add", "a": 2, "b": 3}
  Output: {'result': 5}

  Input:  {"tool": "multiply", "a": 2, "b": 3}
  Output: {'result': 6}

  Input:  {"tool": "unknown", "a": 1, "b": 2}
  Output: {'error': "Unknown tool: 'unknown'. Allowed: ['add', 'multiply']", 'code': 'UNKNOWN_TOOL'}

  Input:  {"tool": "add", "a": "x", "b": 3}
  Output: {'error': "Argument 'a' must be numeric, got str: 'x'", 'code': 'INVALID_ARGUMENT'}

=== Approach 2: Expected-result table ===
  add(2, 3) -> 5
  multiply(2, 3) -> 6
  add(0, 0) -> 0
  multiply(0, 5) -> 0
  add(-1, 1) -> 0

=== Comparison: both approaches with identical inputs ===
  add(2,3): dispatch=5, table=5, match=True
  multiply(2,3): dispatch=6, table=6, match=True
  add(0,0): dispatch=0, table=0, match=True
  multiply(0,5): dispatch=0, table=0, match=True
  add(-1,1): dispatch=0, table=0, match=True
```

## Actual Test Output

```
test_all_table_entries_match_dispatch (test_example.TestCompareApproaches.test_all_table_entries_match_dispatch)
For every entry in the expected-result table, verify that the ... ok
test_correct_result_not_wrong (test_example.TestDeliberateFailure.test_correct_result_not_wrong)
If add(2,3) returned 6 instead of 5, this assertion would fail. ... ok
test_add (test_example.TestDispatchTool.test_add)
add(2,3) → 5 ... ok
test_add_negative (test_example.TestDispatchTool.test_add_negative)
add(-1,1) → 0 ... ok
test_add_zero (test_example.TestDispatchTool.test_add_zero)
add(0,0) → 0 ... ok
test_failed_call_cannot_execute_another (test_example.TestDispatchTool.test_failed_call_cannot_execute_another)
A failed call returns a structured error dict — it does NOT ... ok
test_invalid_json (test_example.TestDispatchTool.test_invalid_json)
Invalid JSON input returns a parse error. ... ok
test_multiply (test_example.TestDispatchTool.test_multiply)
multiply(2,3) → 6 ... ok
test_string_argument_a (test_example.TestDispatchTool.test_string_argument_a)
String 'a' argument returns a structured error. ... ok
test_string_argument_b (test_example.TestDispatchTool.test_string_argument_b)
String 'b' argument returns a structured error. ... ok
test_unknown_tool (test_example.TestDispatchTool.test_unknown_tool)
Unknown tool returns a structured error. ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.000s

OK
```
