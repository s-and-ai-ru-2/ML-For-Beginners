"""R37-T034: token-budget preflight with an intermediate-state trace.

Before text is sent to a model with a limited input size, a "preflight" check
counts the tokens, compares the count with a budget and truncates if needed.
This example does that locally and deterministically, and records the state
after every step.

TEACHING APPROXIMATION: tokens here are whitespace-separated words
(str.split()). Real models use subword tokenizers (e.g. BPE or WordPiece)
that usually produce MORE tokens than words. Do not use these counts to
predict a real model's limits.

Contract
--------
* preflight(text, budget) -> (result, trace)
* budget must be an int >= 0 (bool is not accepted); a negative budget
  raises ValueError. text must be a str.
* result = {"retained": [...], "removed": [...], "removed_count": n,
            "truncated": bool}
* Truncation keeps the FIRST `budget` tokens and drops the rest.

Invariants (checked by check_invariants and by the tests):
  I1  retained + removed == tokens            (nothing lost, order kept)
  I2  len(retained) == min(len(tokens), budget)
  I3  truncated == (removed_count > 0) and removed_count == len(removed)
  I4  the final result equals the last trace state

Worked case: budget 3, "one two three four" -> retained [one, two, three],
1 token removed. Empty input retains nothing.
"""

import sys


def tokenize(text):
    """Teaching approximation: split on any whitespace."""
    return text.split()


def preflight(text, budget):
    if not isinstance(text, str):
        raise ValueError(f"text must be a str, got {type(text).__name__}")
    if isinstance(budget, bool) or not isinstance(budget, int):
        raise ValueError(f"budget must be an int, got {budget!r}")
    if budget < 0:
        raise ValueError(f"budget must be >= 0, got {budget}")

    trace = []

    # Step 1: input received
    trace.append({"step": "input", "text": text, "budget": budget})

    # Step 2: tokenize
    tokens = tokenize(text)
    trace.append({"step": "tokenize", "tokens": list(tokens), "count": len(tokens)})

    # Step 3: compare with budget
    over = len(tokens) > budget
    trace.append({"step": "compare", "count": len(tokens), "budget": budget,
                  "over_budget": over})

    # Step 4: truncate (keep the first `budget` tokens)
    retained, removed = tokens[:budget], tokens[budget:]
    trace.append({"step": "truncate", "retained": list(retained),
                  "removed": list(removed)})

    # Step 5: report
    result = {"retained": list(retained), "removed": list(removed),
              "removed_count": len(removed), "truncated": len(removed) > 0}
    trace.append({"step": "report", **result})
    return result, trace


def check_invariants(result, trace):
    """Return a list of invariant violations (empty list = all hold)."""
    problems = []
    tokens = next(s["tokens"] for s in trace if s["step"] == "tokenize")
    budget = trace[0]["budget"]
    if result["retained"] + result["removed"] != tokens:
        problems.append("I1: retained + removed != tokens")
    if len(result["retained"]) != min(len(tokens), budget):
        problems.append("I2: retained length != min(tokens, budget)")
    if result["removed_count"] != len(result["removed"]) or \
            result["truncated"] != (result["removed_count"] > 0):
        problems.append("I3: removed_count/truncated inconsistent")
    last = {k: v for k, v in trace[-1].items() if k != "step"}
    if last != result:
        problems.append("I4: final result != last trace state")
    return problems


def format_trace(trace):
    lines = []
    for state in trace:
        fields = ", ".join(f"{k}={v!r}" for k, v in state.items() if k != "step")
        lines.append(f"  {state['step']:>8}: {fields}")
    return "\n".join(lines)


CASES = [
    ("worked case", "one two three four", 3),
    ("empty input", "", 3),
    ("exactly at budget", "one two three", 3),
    ("budget zero", "one two", 0),
]


def main():
    failed = False
    for name, text, budget in CASES:
        result, trace = preflight(text, budget)
        problems = check_invariants(result, trace)
        print(f"{name}: text={text!r} budget={budget}")
        print(format_trace(trace))
        print(f"  invariants: {'OK' if not problems else problems}")
        failed = failed or bool(problems)
    try:
        preflight("one two", -1)
    except ValueError as exc:
        print(f"negative budget: rejected ({exc})")
    if failed:
        print("FAIL: invariant violated", file=sys.stderr)
        return 1
    print(f"OK: {len(CASES)} cases, all invariants hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
