"""Token-budget preflight fixture.
TEACHING APPROXIMATION: tokens are whitespace-separated words, NOT the
tokenizer of any real model. Real tokenizers split text differently."""


def preflight(text, budget):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(budget, bool) or not isinstance(budget, int):
        raise TypeError("budget must be an integer")
    if budget < 0:
        raise ValueError("budget must not be negative")

    tokens = text.split()
    # Boundary decision: a prompt with exactly `budget` tokens fits and is
    # NOT truncated. Truncation starts only at budget + 1 tokens.
    retained = tokens[:budget]
    removed = len(tokens) - len(retained)
    return {
        "budget": budget,
        "retained": retained,
        "removed": removed,
        "truncated": removed > 0,
        "tokenizer": "whitespace (teaching approximation)",
    }


if __name__ == "__main__":
    print(preflight("one two three four", 3))
    print(preflight("", 3))
