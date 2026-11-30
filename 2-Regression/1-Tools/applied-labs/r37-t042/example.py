"""
R37-T042: Typed tool dispatch — compare two approaches.

Extends 2-Regression/1-Tools/README.md.

This module dispatches local JSON calls for add(a,b) and multiply(a,b) through
an explicit allowlist and numeric argument validation. It compares a direct
dispatch implementation with an explicit expected-result table using identical
inputs.

This is a **local contract fixture**, not a full MCP transport implementation.
It demonstrates tool dispatch patterns without any network transport, model
download, or external service.
"""
import json


# --- Approach 1: Direct dispatch via allowlist ---

TOOL_ALLOWLIST = {
    "add": lambda a, b: a + b,
    "multiply": lambda a, b: a * b,
}


def dispatch_tool(request_json: str) -> dict:
    """
    Dispatch a JSON tool call through an explicit allowlist with numeric
    argument validation.

    Args:
        request_json: A JSON string with keys "tool", "a", and "b".

    Returns:
        A dict with either:
            - {"result": <value>} on success
            - {"error": <message>, "code": <error_code>} on failure

    Error policy: a failed call returns a structured error and cannot
    execute another tool (no fallback dispatch).
    """
    try:
        request = json.loads(request_json)
    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON: {e}", "code": "PARSE_ERROR"}

    tool_name = request.get("tool")
    if tool_name not in TOOL_ALLOWLIST:
        return {
            "error": f"Unknown tool: {tool_name!r}. Allowed: {sorted(TOOL_ALLOWLIST)}",
            "code": "UNKNOWN_TOOL",
        }

    a = request.get("a")
    b = request.get("b")

    # Numeric argument validation
    for name, value in [("a", a), ("b", b)]:
        if not isinstance(value, (int, float)):
            return {
                "error": f"Argument '{name}' must be numeric, got {type(value).__name__}: {value!r}",
                "code": "INVALID_ARGUMENT",
            }

    func = TOOL_ALLOWLIST[tool_name]
    return {"result": func(a, b)}


# --- Approach 2: Explicit expected-result table ---

EXPECTED_RESULTS = {
    ("add", 2, 3): 5,
    ("multiply", 2, 3): 6,
    ("add", 0, 0): 0,
    ("multiply", 0, 5): 0,
    ("add", -1, 1): 0,
}


def lookup_expected(tool_name: str, a, b):
    """Look up the expected result from the pre-computed table."""
    key = (tool_name, a, b)
    if key in EXPECTED_RESULTS:
        return {"result": EXPECTED_RESULTS[key]}
    return {"error": f"No expected result for {key}", "code": "NOT_IN_TABLE"}


if __name__ == "__main__":
    print("=== Approach 1: Direct dispatch ===")
    test_cases = [
        '{"tool": "add", "a": 2, "b": 3}',
        '{"tool": "multiply", "a": 2, "b": 3}',
        '{"tool": "unknown", "a": 1, "b": 2}',
        '{"tool": "add", "a": "x", "b": 3}',
    ]
    for tc in test_cases:
        print(f"  Input:  {tc}")
        print(f"  Output: {dispatch_tool(tc)}")
        print()

    print("=== Approach 2: Expected-result table ===")
    for (tool, a, b), expected in EXPECTED_RESULTS.items():
        print(f"  {tool}({a}, {b}) -> {expected}")

    print()
    print("=== Comparison: both approaches with identical inputs ===")
    for (tool, a, b), expected in EXPECTED_RESULTS.items():
        dispatch_result = dispatch_tool(json.dumps({"tool": tool, "a": a, "b": b}))
        table_result = lookup_expected(tool, a, b)
        match = dispatch_result["result"] == table_result["result"] == expected
        print(f"  {tool}({a},{b}): dispatch={dispatch_result['result']}, "
              f"table={table_result['result']}, match={match}")
