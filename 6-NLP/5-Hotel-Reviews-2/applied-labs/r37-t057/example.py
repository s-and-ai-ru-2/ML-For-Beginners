"""Token-budget preflight worked example (teaching approximation).

This module implements a deterministic whitespace-token preflight check against
a configured token budget. The whitespace tokenizer is a teaching approximation
only and does NOT represent a real model's subword/BPE tokenizer.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json

TOKENIZER_LABEL = (
    "teaching approximation (whitespace split), not a real model tokenizer"
)


@dataclass(frozen=True)
class PreflightResult:
    """Result of checking whitespace-tokenized text against a token budget."""

    tokenizer_note: str
    budget: int
    total_tokens: int
    retained_tokens: list[str]
    removed_tokens: list[str]
    removed_count: int
    truncated: bool


def whitespace_tokenize(text: str) -> list[str]:
    """Split text on whitespace as a deterministic teaching approximation."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return text.split()


def preflight_token_budget(text: str, budget: int) -> PreflightResult:
    """Check prompt length against budget and report retained/removed tokens."""
    if isinstance(budget, bool) or not isinstance(budget, int):
        raise TypeError("budget must be an integer")
    if budget < 0:
        raise ValueError("budget must be non-negative")

    tokens = whitespace_tokenize(text)
    retained = tokens[:budget]
    removed = tokens[budget:]
    return PreflightResult(
        tokenizer_note=TOKENIZER_LABEL,
        budget=budget,
        total_tokens=len(tokens),
        retained_tokens=retained,
        removed_tokens=removed,
        removed_count=len(removed),
        truncated=len(removed) > 0,
    )


def format_preflight_report(result: PreflightResult) -> str:
    """Format a PreflightResult as deterministic JSON text."""
    return json.dumps(asdict(result), indent=2)


def main(argv: list[str] | None = None) -> int:
    """Run the token-budget preflight CLI on the worked fixture or custom args."""
    parser = argparse.ArgumentParser(
        description="Deterministic whitespace token-budget preflight check."
    )
    parser.add_argument(
        "--text",
        default="one two three four",
        help='Input text to tokenize (default: "one two three four")',
    )
    parser.add_argument(
        "--budget",
        type=int,
        default=3,
        help="Non-negative token budget (default: 3)",
    )
    args = parser.parse_args(argv)
    result = preflight_token_budget(args.text, args.budget)
    print(format_preflight_report(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
