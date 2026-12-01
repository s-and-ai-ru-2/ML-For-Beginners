"""Allowlisted action policy. SIMULATION: stub executor, no real tools run."""
ALLOWED = {"read": {"path": str}, "list": {"path": str}}
CASES = [  # (action, should_execute)
    ({"tool": "read", "args": {"path": "a.txt"}}, True),
    ({"tool": "list", "args": {"path": "docs"}}, True),
    ({"tool": "delete", "args": {"path": "a.txt"}}, False),
    ({"tool": "read", "args": {}}, False),
    ({"tool": "read", "args": {"path": 42}}, False),
    ({"tool": "read", "args": {"path": "a.txt", "mode": "w"}}, False),
]


def validate(action, level=3):
    """Checks run in order: 1 tool allowed; 2 required args present; 3 types and no extra args."""
    if not isinstance(action, dict):
        raise TypeError("action must be a dict")
    if level not in (1, 2, 3):
        raise ValueError("level must be 1, 2 or 3")
    schema, args, checks = ALLOWED.get(action.get("tool")), action.get("args", {}), 1
    if schema is None:
        return {"ok": False, "reason": "unknown_tool", "checks": checks}
    if level >= 2:
        checks += 1
        if any(k not in args for k in schema):
            return {"ok": False, "reason": "missing_argument", "checks": checks}
    if level >= 3:
        checks += 1
        if set(args) != set(schema) or not all(isinstance(args[k], t) for k, t in schema.items()):
            return {"ok": False, "reason": "invalid_argument", "checks": checks}
    return {"ok": True, "reason": "allowed", "checks": checks}


def run(actions, executor, level=3):
    """Validate first; only accepted actions reach the executor."""
    out = []
    for a in actions:
        v = validate(a, level)
        if v["ok"]:
            executor(a)
        out.append(v)
    return out


def compare(levels=(1, 2, 3)):
    """Per level: (correct decisions, bad actions executed, checks performed)."""
    table = {}
    for lv in levels:
        v = run([a for a, _ in CASES], lambda a: None, lv)
        truth = [t for _, t in CASES]
        table[lv] = (sum(x["ok"] == t for x, t in zip(v, truth)),
                     sum(x["ok"] and not t for x, t in zip(v, truth)),
                     sum(x["checks"] for x in v))
    return table


if __name__ == "__main__":
    for lv, (c, u, n) in compare().items():
        print(f"level {lv}: correct {c}/6, bad executed {u}, checks {n}")
