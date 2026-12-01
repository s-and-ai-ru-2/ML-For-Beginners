# R37-T054: Security-scenario rubric (invariant and state trace)

**This is a SIMULATION / teaching fixture.** Three fictional scenarios; no real system is assessed.

## Lesson connection
The lesson stresses evidence and reasoning in real-world ML scenarios. This fixture encodes each scenario as asset, threat, control and residual risk, and checks only the structure. Human review judges the explanation. The keyword mapping for control relevance is a teaching approximation.

## Run

    python3 -m unittest discover -s 9-Real-World/1-Applications/applied-labs/r37-t054 -p "test_*.py" -v
    python3 9-Real-World/1-Applications/applied-labs/r37-t054/example.py

## Expected behavior

- Complete scenario: pass
- Missing asset: fail
- Control unrelated to the threat (or unknown threat): review
- Invariant: the final verdict always agrees with the recorded step trace (completeness, then control relevance)

## What this does NOT establish
Real risk levels, real control effectiveness, or whether an explanation is actually good.
