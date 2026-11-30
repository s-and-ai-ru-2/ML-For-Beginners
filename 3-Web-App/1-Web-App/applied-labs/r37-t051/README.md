# R37-T051: Typed tool dispatch (offline service adapter)

**This is a SIMULATION / MOCK.** It is a local contract fixture, not an MCP transport implementation.

## Run

    python3 -m unittest discover -s 3-Web-App/1-Web-App/applied-labs/r37-t051 -p "test_*.py" -v
    python3 3-Web-App/1-Web-App/applied-labs/r37-t051/example.py

## Fixture and expected output

- add(2,3) returns {"ok": true, "result": 5}
- multiply(2,3) returns {"ok": true, "result": 6}
- Unknown tool returns error code unknown_tool
- String argument a returns error code invalid_arguments
- A failed call never executes any tool (checked with a spy)

## What this mock does NOT establish

Real network latency, authentication, timeouts, retries, rate limits, real service error formats, or the real MCP protocol.
