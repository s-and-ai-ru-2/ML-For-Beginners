"""
R37-T041: Token-budget preflight — boundary-case lesson extension.

Extends 6-NLP/3-Translation-Sentiment/README.md.

This module implements a deterministic local whitespace-token fixture that checks
prompt length against a configured budget. It reports retained tokens and
truncation explicitly.

NOTE: The tokenizer used here is a **teaching approximation** that splits on
whitespace. It is NOT the model's real tokenizer (e.g., BPE, SentencePiece).
Real tokenizers handle subword units, special tokens, and punctuation differently.
This simplification is intentional to illustrate the concept of token budgeting
without requiring any model download or external dependency.
"""


def token_budget_preflight(text: str, budget: int) -> dict:
    """
    Check prompt length against a configured token budget using whitespace
    tokenization (a teaching approximation).

    Args:
        text: The input text to tokenize.
        budget: Maximum number of tokens to retain. Must be non-negative.

    Returns:
        A dict with keys:
            - "retained_tokens": list of tokens kept within the budget
            - "removed_count": number of tokens that were truncated
            - "total_tokens": total number of tokens before truncation
            - "within_budget": whether the text fits within the budget

    Raises:
        ValueError: If budget is negative.
    """
    if budget < 0:
        raise ValueError(f"Budget must be non-negative, got {budget}")

    # Teaching approximation: whitespace tokenizer
    # Real tokenizers (BPE, SentencePiece, etc.) behave very differently.
    tokens = text.split() if text.strip() else []

    total = len(tokens)
    retained = tokens[:budget]
    removed = total - len(retained)

    return {
        "retained_tokens": retained,
        "removed_count": removed,
        "total_tokens": total,
        "within_budget": removed == 0,
    }


if __name__ == "__main__":
    # Demonstration: budget 3 with "one two three four"
    result = token_budget_preflight("one two three four", budget=3)
    print(f"Input:           'one two three four'")
    print(f"Budget:          3")
    print(f"Retained tokens: {result['retained_tokens']}")
    print(f"Removed count:   {result['removed_count']}")
    print(f"Within budget:   {result['within_budget']}")
    print()
    print("NOTE: This tokenizer is a teaching approximation (whitespace split),")
    print("      not the model's real tokenizer.")
