# R37-T034: Token-budget preflight (invariants and state trace)

A small, local example for the [Sentiment analysis with hotel reviews](../../README.md) lesson. Before review text is sent to any model with a limited input size, a **preflight** step does three things: it counts the tokens, compares the count with a budget, and truncates if needed. It reports exactly what was kept and what was dropped. This lab records the state after every step and tests the invariants that link that state to the final output.

**Prerequisites:** Python 3.8+ only. No NLTK, no dataset, no model download, no GPU or network.

> **⚠️ Teaching approximation, not a real tokenizer.** Here a "token" is a whitespace-separated word (`str.split()`). Real language models use subword tokenizers such as BPE or WordPiece. These usually produce **more** tokens than words and count punctuation differently. Nothing in this lab predicts a real model's token count or limits.

## How this connects to the lesson

The lesson's pipeline splits review text into words (for example, to remove stop words) and then passes it to VADER. In a pipeline built around a model, there is one more step before the text is sent: making sure each review fits the model's input size. This lab makes three things explicit:

- **Tokenization boundary:** what counts as one token, here any run of non-whitespace characters.
- **Resource budget:** the maximum number of tokens allowed, an `int >= 0`.
- **Preflight reporting:** what was retained, what was removed, and whether truncation happened, reported explicitly rather than silently.

## Steps recorded in the trace

| Step | State recorded |
|---|---|
| `input` | `text`, `budget` |
| `tokenize` | `tokens`, `count` |
| `compare` | `count`, `budget`, `over_budget` |
| `truncate` | `retained` (first `budget` tokens), `removed` (the rest) |
| `report` | `retained`, `removed`, `removed_count`, `truncated` |

### Invariants

- **I1:** `retained + removed == tokens`. No token is lost, and the order is kept.
- **I2:** `len(retained) == min(len(tokens), budget)`.
- **I3:** `removed_count == len(removed)`, and `truncated == (removed_count > 0)`.
- **I4:** the returned result equals the last trace state.

## Fixture and expected output

| Case | Text | Budget | Retained | Removed |
|---|---|---|---|---|
| worked case | `"one two three four"` | 3 | `[one, two, three]` | 1 (`four`) |
| empty input | `""` | 3 | `[]` | 0 |
| exactly at budget | `"one two three"` | 3 | all 3 | 0 (not truncated) |
| budget zero | `"one two"` | 0 | `[]` | 2 |
| negative budget | `"one two"` | −1 | rejected with `ValueError` | |

From the repository root:

```bash
python3 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t034/example.py
```

For the worked case, the trace looks like this:

```
worked case: text='one two three four' budget=3
     input: text='one two three four', budget=3
  tokenize: tokens=['one', 'two', 'three', 'four'], count=4
   compare: count=4, budget=3, over_budget=True
  truncate: retained=['one', 'two', 'three'], removed=['four']
    report: retained=['one', 'two', 'three'], removed=['four'], removed_count=1, truncated=True
  invariants: OK
```

The run ends with `negative budget: rejected (...)` and `OK: 4 cases, all invariants hold` (exit code 0). If an invariant breaks, the script exits with code 1.

## Tests

```bash
python3 -m unittest discover -s 6-NLP/5-Hotel-Reviews-2/applied-labs/r37-t034 -p "test_*.py" -v
```

- The tests check every intermediate state of the worked case.
- They check the invariants on 48 combinations of text and budget, plus the boundaries (exactly at budget, one over, budget 0, whitespace only) and invalid types.
- They confirm that deliberately wrong results are caught: a lost token, an off-by-one budget, and a trace that doesn't match the result.
- In a fresh process, a broken truncation makes the script exit with code 1.

## Where the simplifications stop

- **Words are not model tokens.** See the warning above. Real token counts need the model's own tokenizer.
- **Truncation simply keeps the first tokens.** Real systems may keep the end of the text, summarize it, or split it into chunks.
- **Budgets here are token counts only.** Real limits can also include system prompts, output tokens, and special tokens.
