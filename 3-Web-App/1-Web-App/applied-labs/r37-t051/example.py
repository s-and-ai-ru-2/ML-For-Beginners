"""Local contract fixture for typed tool dispatch.
SIMULATION: not an MCP transport, no network, no real service."""
import json


def add(a, b):
    return a + b


def multiply(a, b):
    return a * b


# The "external dependency" sits behind this mapping of callables.
# A real service adapter could be swapped in without changing dispatch().
LOCAL_TOOLS = {"add": add, "multiply": multiply}


def _error(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def _is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def dispatch(request, tools=None):
    tools = LOCAL_TOOLS if tools is None else tools
    if not isinstance(request, dict):
        return _error("invalid_request", "request must be an object")
    name = request.get("tool")
    args = request.get("arguments")
    if not isinstance(name, str) or name not in tools:
        return _error("unknown_tool", f"tool not allowed: {name!r}")
    if not isinstance(args, dict) or set(args) != {"a", "b"}:
        return _error("invalid_arguments", "arguments must be exactly a and b")
    if not (_is_number(args["a"]) and _is_number(args["b"])):
        return _error("invalid_arguments", "a and b must be numbers")
    # Everything is validated BEFORE any tool runs; at most one tool is called.
    return {"ok": True, "result": tools[name](args["a"], args["b"])}


def dispatch_json(text, tools=None):
    try:
        request = json.loads(text)
    except json.JSONDecodeError:
        return json.dumps(_error("invalid_json", "could not parse JSON"))
    return json.dumps(dispatch(request, tools))


if __name__ == "__main__":
    print(dispatch_json('{"tool": "add", "arguments": {"a": 2, "b": 3}}'))
    print(dispatch_json('{"tool": "multiply", "arguments": {"a": 2, "b": 3}}'))
