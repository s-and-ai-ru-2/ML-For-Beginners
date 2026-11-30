# R37-T039: Prompt-length preflight with a token budget

Part of [Introduction to natural language processing](../../README.md). Python 3
standard library only; no model, download, GPU, or paid service. All text is
FICTIONAL (simulation).

## Run
    python3 6-NLP/1-Introduction-to-NLP/applied-labs/r37-t039/example.py
    python3 -m unittest discover -s 6-NLP/1-Introduction-to-NLP/applied-labs/r37-t039 -p "test_*.py"

## Tokenizer: a teaching approximation
Tokens are `text.split()` (whitespace). This is NOT the tokenizer of any real
model. Real model tokenizers usually split into sub-word pieces, so their token
counts differ. Here "world!" is one token and "don't" is one token.

## Worked input -> output
Budget 3 on "one two three four":

| i | token | kept? |
|---|-------|-------|
| 0 | one | yes |
| 1 | two | yes |
| 2 | three | yes |
| 3 | four | no (removed) |

Result: retained = [one, two, three], total = 4, removed = 1, truncated = True.
Empty input retains nothing (removed 0, truncated False). A negative budget is
rejected with `budget must be a non-negative integer, got -1`. A non-integer
budget, a bool budget and non-string text are also rejected; nothing is
silently repaired.

Expected output:

    tokenizer: whitespace split (teaching approximation, not a real model tokenizer)
    basic: budget=3 total=4 retained=['one', 'two', 'three'] removed=1 truncated=True
    empty: budget=3 total=0 retained=[] removed=0 truncated=False
    zero_budget: budget=0 total=2 retained=[] removed=2 truncated=True
    negative_budget: ERROR budget must be a non-negative integer, got -1
    recovered: budget=3 total=4 retained=['one', 'two', 'three'] removed=1 truncated=True
    compare budget=2: retained=2 removed=6 retention_ratio=0.250
    compare budget=4: retained=4 removed=4 retention_ratio=0.500
    compare budget=8: retained=8 removed=0 retention_ratio=1.000

## Comparison of three configurations
Same 8-token prompt ("the cat sat on the mat and slept"), three budgets.
Metric: retention ratio = retained / total, plus the removed count.

| budget | retained | removed | retention ratio |
|--------|----------|---------|-----------------|
| 2 | 2 | 6 | 0.250 |
| 4 | 4 | 4 | 0.500 |
| 8 | 8 | 0 | 1.000 |

Correctness: for every budget, retained + removed = total, and the retained
tokens are the first `budget` tokens in order (checked in the tests).
Observed trade-off in this simulation: a smaller budget lets fewer tokens
through but loses more of the prompt; a larger budget keeps more of the prompt
but lets more tokens through. The budget is a stand-in for a resource limit.
Nothing here measures real model cost, speed, accuracy or quality.

## Scope and limitations
- Whitespace splitting is a teaching approximation; counts will not match a real
  model's token counts.
- Hand-written fixtures (a simulation): no model is called, so nothing is said
  about real-world model accuracy or behavior.
- Truncation keeps the first tokens and drops the rest; real systems may choose
  differently, and cutting text can change its meaning.
- Not tested against real hardware or cloud services; none are used.
