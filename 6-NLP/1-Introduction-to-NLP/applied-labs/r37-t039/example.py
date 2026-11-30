"""R37-T039: prompt-length preflight with a token budget (teaching example).

Local, deterministic, standard library only. All text is FICTIONAL, hand-written
(simulation): no model is called and nothing is downloaded.

TOKENIZER: text.split() -- split on whitespace. This is a TEACHING
APPROXIMATION, not the tokenizer of any real model. Real model tokenizers
usually split text into sub-word pieces, so their counts differ: punctuation
stays attached here ("world!" is one token) and "don't" is one token.

Contract:
  preflight(text, budget) keeps the first `budget` tokens and reports
    budget, total, retained (the kept tokens), removed (how many were cut)
    and truncated (True when removed > 0).
  - budget 3, "one two three four" -> retained [one, two, three], removed 1
  - empty text                     -> retained [], removed 0, truncated False
  - negative budget                -> PreflightError (a ValueError)
Also rejected, never repaired: a non-integer or bool budget, non-string text.

Metric for comparing configurations:
  retention_ratio = retained tokens / total tokens
  (defined as 1.0 when total is 0: nothing was lost). Larger budget -> higher
  ratio and fewer removed tokens, but more tokens pass through. The budget
  stands in for a resource limit; this says nothing about real model cost
  or accuracy.
"""

TOKENIZER_NOTE = "whitespace split (teaching approximation, not a real model tokenizer)"


class PreflightError(ValueError):
    """Raised for a budget or text the preflight is not defined for."""


def tokenize(text):
    return text.split()


def _check(text, budget):
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 0:
        raise PreflightError(
            f"budget must be a non-negative integer, got {budget!r}")
    if not isinstance(text, str):
        raise PreflightError(
            f"text must be a string, got {type(text).__name__}")


def preflight(text, budget):
    _check(text, budget)
    tokens = tokenize(text)
    retained = tokens[:budget]
    removed = len(tokens) - len(retained)
    return {
        "budget": budget,
        "total": len(tokens),
        "retained": retained,
        "removed": removed,
        "truncated": removed > 0,
    }


def retention_ratio(report):
    total = report["total"]
    return 1.0 if total == 0 else len(report["retained"]) / total


def compare(text, budgets):
    rows = []
    for b in budgets:
        r = preflight(text, b)
        rows.append({
            "budget": b,
            "retained_count": len(r["retained"]),
            "removed": r["removed"],
            "retention_ratio": retention_ratio(r),
        })
    return rows


def format_report(text, budget):
    try:
        r = preflight(text, budget)
    except PreflightError as e:
        return f"ERROR {e}"
    return (f"budget={r['budget']} total={r['total']} retained={r['retained']} "
            f"removed={r['removed']} truncated={r['truncated']}")


# FICTIONAL fixtures (simulation). "recovered" repeats the first valid input
# AFTER the failure, to show recovery.
CASES = [
    ("basic", "one two three four", 3),
    ("empty", "", 3),
    ("zero_budget", "one two", 0),
    ("negative_budget", "one two three four", -1),
    ("recovered", "one two three four", 3),
]
COMPARE_TEXT = "the cat sat on the mat and slept"  # 8 whitespace tokens
COMPARE_BUDGETS = (2, 4, 8)


def output_lines():
    lines = [f"tokenizer: {TOKENIZER_NOTE}"]
    for name, text, budget in CASES:
        lines.append(f"{name}: {format_report(text, budget)}")
    for row in compare(COMPARE_TEXT, COMPARE_BUDGETS):
        lines.append(
            f"compare budget={row['budget']}: retained={row['retained_count']} "
            f"removed={row['removed']} "
            f"retention_ratio={row['retention_ratio']:.3f}")
    return lines


def main():
    print("\n".join(output_lines()))


if __name__ == "__main__":
    main()
