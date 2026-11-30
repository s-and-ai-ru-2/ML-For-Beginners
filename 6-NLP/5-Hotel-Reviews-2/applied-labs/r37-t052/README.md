# R37-T052: Token-budget preflight (boundary-case lesson extension)

**This is a SIMULATION / teaching fixture.** Tokens are whitespace-separated words, a teaching approximation and NOT the tokenizer of any real model.

## Lesson connection
The lesson works with tokenized review text. This fixture shows one preflight step: checking text length against a budget before processing, and reporting what was kept and removed. Its simplifications stop at real tokenization (subwords, punctuation, special tokens) and real model limits.

## Run

    python3 -m unittest discover -s 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t052 -p "test_*.py" -v
    python3 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t052/example.py

## Fixture and expected output

- Budget 3, "one two three four": retained [one, two, three], removed 1, truncated True
- Budget 3, "one two three" (exact boundary): removed 0, truncated False
- Budget 3, "" (empty): retained [], removed 0
- Budget 0, "one two": retained [], removed 2
- Negative budget: ValueError. Non-integer budget or non-string text: TypeError

## Boundary decision
A prompt with exactly as many tokens as the budget fits. Truncation starts at budget + 1 tokens.

## What this does NOT establish
Real tokenizer counts, real model context limits, or model performance on truncated text.
