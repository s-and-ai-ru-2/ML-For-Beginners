# Token-Budget Preflight Worked Example (`R37-T057`)

This lab extends [Sentiment analysis with hotel reviews](../../README.md) with a deterministic local token-budget preflight check implemented using only the Python 3 standard library.

> **Important limitation:** The whitespace tokenizer (`str.split()`) used here is a **teaching approximation**, not a real model's subword/BPE tokenizer. No external model, API, GPU, or dataset download is used.

## Worked Input-to-Output Explanation

1. **Input**:
   - `text`: `"one two three four"`
   - `budget`: `3`
2. **Tokenization (teaching approximation)**:
   - `"one two three four".split()` produces 4 whitespace-delimited tokens: `["one", "two", "three", "four"]`.
3. **Budget Preflight Check**:
   - `retained_tokens`: `tokens[:3]` -> `["one", "two", "three"]`
   - `removed_tokens`: `tokens[3:]` -> `["four"]`
   - `removed_count`: `1`
   - `truncated`: `true`
4. **Expected Output** (from `python3 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t057/example.py`):

```json
{
  "tokenizer_note": "teaching approximation (whitespace split), not a real model tokenizer",
  "budget": 3,
  "total_tokens": 4,
  "retained_tokens": [
    "one",
    "two",
    "three"
  ],
  "removed_tokens": [
    "four"
  ],
  "removed_count": 1,
  "truncated": true
}
```

## Boundary and Failure Scenarios

- **Empty or whitespace-only input** (`""`, `"   \t\n  "` with `budget=3`): retains `[]`, reports `removed_count: 0` and `truncated: false`.
- **Zero budget** (`"one two"` with `budget=0`): retains `[]`, removes `["one", "two"]` (`removed_count: 2`, `truncated: true`).
- **Negative budget** (`budget=-1`): rejected with `ValueError`.
- **Invalid types** (non-string `text` or non-integer/boolean `budget`): rejected with `TypeError`.

## How to Run

From the repository root:

```bash
python3 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t057/example.py
```

Run the regression and unit tests:

```bash
python3 -m unittest discover -s 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t057 -p "test_*.py"
```
