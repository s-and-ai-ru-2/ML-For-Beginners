# R37-T044: Nearest-Centroid Assignment — Invariant and State Trace

**Extends:** [5-Clustering/1-Visualize/README.md](../../README.md)

## Overview

This applied lab assigns 2D points to two fixed centroids using squared
Euclidean distance and a declared first-centroid tie rule. It records the
intermediate state after each step and tests the invariant linking that state
to the final output.

> **⚠️ Teaching fixture:** This demonstrates only the **assignment step** of
> clustering. It does NOT perform centroid updates, iteration, or convergence
> checking. A full k-means algorithm would iterate assignment and update steps
> until convergence.

## How it relates to the lesson

The Clustering Visualization lesson introduces how data points are grouped by
proximity to cluster centers. This lab implements the core assignment step in
its simplest form — fixed centroids, explicit distance calculation, and a
documented tie-breaking rule — to build intuition before the full algorithm.

## Worked Example

Centroids: `C0 = (0,0)`, `C1 = (4,0)`

| Point | d²(C0) | d²(C1) | Assigned | Note |
|-------|--------|--------|----------|------|
| (1,0) | 1 | 9 | C0 | Closer to C0 |
| (3,0) | 9 | 1 | C1 | Closer to C1 |
| (2,0) | 4 | 4 | C0 | **Tie → first-centroid rule** |

Result: `[0, 1, 0]`

## Invocation

```bash
cd 5-Clustering/1-Visualize/applied-labs/r37-t044
python3 example.py
```

## Running tests

```bash
python3 -m unittest discover -s 5-Clustering/1-Visualize/applied-labs/r37-t044 -p "test_*.py"
```

## Prerequisites

- Python 3 standard library only. No external packages required.
