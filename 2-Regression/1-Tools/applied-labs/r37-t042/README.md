# R37-T042: Typed Tool Dispatch — Compare Two Approaches

**Extends:** [2-Regression/1-Tools/README.md](../../README.md)

## Overview

This applied lab demonstrates a typed tool dispatch system that routes JSON
calls for `add(a,b)` and `multiply(a,b)` through an explicit allowlist with
numeric argument validation. It compares the direct implementation with an
explicit expected-result table using identical inputs.

> **⚠️ Local contract fixture:** This is NOT a full MCP transport
> implementation. There is no network transport, schema negotiation, or
> streaming. The focus is on dispatch, validation, and error handling patterns.

## How it relates to the lesson

The Regression Tools lesson introduces the software tools used in ML workflows.
This lab illustrates how tools can be invoked through a typed dispatch layer —
validating inputs, routing to the correct function, and returning structured
results or errors — a pattern used in ML toolchains and agent frameworks.

**Where the simplification stops:** A real tool dispatch system would include
JSON Schema validation, transport protocols, authentication, timeouts, and
retry logic.

## Invocation

```bash
cd 2-Regression/1-Tools/applied-labs/r37-t042
python3 example.py
```

### Expected output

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

=== Comparison: both approaches with identical inputs ===
  add(2,3): dispatch=5, table=5, match=True
  multiply(2,3): dispatch=6, table=6, match=True
  ...
```

## Running tests

```bash
python3 -m unittest discover -s 2-Regression/1-Tools/applied-labs/r37-t042 -p "test_*.py"
```

## Prerequisites

- Python 3 standard library only. No external packages required.
