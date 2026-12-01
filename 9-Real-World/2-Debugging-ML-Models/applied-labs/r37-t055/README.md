# R37-T055: Allowlisted action policy (evaluation experiment)

**This is a SIMULATION / teaching fixture.** The executor is a stub; no real tool runs and no model is evaluated.

## Lesson connection
The lesson is about checking and refusing before acting. This fixture validates each proposed action (tool allowed, then required arguments, then types) before anything reaches the executor, and records why an action was rejected.

## Experiment: three strictness levels, same six actions
- Level 1: tool allowlist only
- Level 2: plus required arguments
- Level 3: plus argument types and no extra arguments

| Level | Correct decisions | Bad actions executed | Checks performed |
|---|---|---|---|
| 1 | 3 of 6 | 3 | 6 |
| 2 | 4 of 6 | 2 | 11 |
| 3 | 6 of 6 | 0 | 15 |

Trade-off observed: stricter validation lets no bad action through but performs more checks per action. This says nothing about real-world model accuracy or real system speed.

## Run

    python3 -m unittest discover -s 9-Real-World/2-Debugging-ML-Models/applied-labs/r37-t055 -p "test_*.py" -v
    python3 9-Real-World/2-Debugging-ML-Models/applied-labs/r37-t055/example.py

## What this does NOT establish
Real tool security, real latency, or the behavior of any trained model.
