# R37-T041: Token-Budget Preflight — Boundary-Case Lesson Extension

**Extends:** [6-NLP/3-Translation-Sentiment/README.md](../../README.md)

## Overview

This applied lab demonstrates a **token-budget preflight check** using a
deterministic local whitespace-token fixture. It checks prompt length against a
configured budget and reports retained tokens and truncation explicitly.

> **⚠️ Teaching approximation:** The tokenizer used here splits on whitespace.
> It is **not** the model's real tokenizer (e.g., BPE, SentencePiece). Real
> tokenizers handle subword units, special tokens, and punctuation differently.
> This simplification is intentional to illustrate the concept of token
> budgeting without requiring any external dependency.

## How it relates to the lesson

The Translation and Sentiment lesson discusses NLP pipelines that process text
through models with finite context windows. Before sending text to a model, it
is essential to verify that the prompt fits within the model's token budget.
This lab illustrates that preflight step with a simplified local tokenizer,
focusing on boundary cases (exact fit, over-budget, empty input, invalid budget).

**Where the simplification stops:** A real preflight would use the model's
actual tokenizer (e.g., `tiktoken` for GPT, `sentencepiece` for T5) and account
for special tokens, prompt templates, and multi-byte characters.

## Invocation

```bash
cd 6-NLP/3-Translation-Sentiment/applied-labs/r37-t041
python3 example.py
```

### Expected output

```
Input:           'one two three four'
Budget:          3
Retained tokens: ['one', 'two', 'three']
Removed count:   1
Within budget:   False

NOTE: This tokenizer is a teaching approximation (whitespace split),
      not the model's real tokenizer.
```

## Fixture and boundary cases

| Input | Budget | Retained | Removed | Boundary decision |
|-------|--------|----------|---------|-------------------|
| `"one two three four"` | 3 | `[one, two, three]` | 1 | Budget < tokens: truncate |
| `""` | 5 | `[]` | 0 | Empty input: nothing to retain |
| `"hello"` | -1 | — | — | Negative budget: reject (ValueError) |
| `"hello world"` | 0 | `[]` | 2 | Zero budget: retain nothing |
| `"a b c"` | 3 | `[a, b, c]` | 0 | Budget == tokens: exact fit |

## Running tests

```bash
python3 -m unittest discover -s 6-NLP/3-Translation-Sentiment/applied-labs/r37-t041 -p "test_*.py"
```

## Prerequisites

- Python 3 standard library only. No external packages required.
