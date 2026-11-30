# R37-T043: Bounded Conversation Memory — Worked Example with Checks

**Extends:** [7-TimeSeries/2-ARIMA/README.md](../../README.md)

## Overview

This applied lab implements a bounded conversation memory that stores at most
three records in arrival order (FIFO eviction) and exposes a **copy** to callers.

> **⚠️ Teaching fixture:** This is a simplified local demonstration of the
> sliding-window concept, not a production memory system (no persistence, no
> threading, no serialization).

## How it relates to the lesson

ARIMA models work with a fixed window of historical observations — using recent
data to forecast the future while discarding older observations. Bounded
conversation memory illustrates the same principle: keep the most recent N
records, evict the oldest, and use the window for downstream decisions.

**Where the simplification stops:** A real conversation memory would handle
serialization, concurrent access, token counting (not record counting), and
persistence across sessions.

## Worked Example

```
Step 1: add('A') → stored: ['A']
Step 2: add('B') → stored: ['A', 'B']
Step 3: add('C') → stored: ['A', 'B', 'C']
Step 4: add('D') → stored: ['B', 'C', 'D']     ← 'A' evicted (FIFO)

Final: ['B', 'C', 'D']
```

**Copy isolation:** `get_records()` returns a deep copy. Mutating it does not
alter stored memory.

## Invocation

```bash
cd 7-TimeSeries/2-ARIMA/applied-labs/r37-t043
python3 example.py
```

## Running tests

```bash
python3 -m unittest discover -s 7-TimeSeries/2-ARIMA/applied-labs/r37-t043 -p "test_*.py"
```

## Prerequisites

- Python 3 standard library only. No external packages required.
