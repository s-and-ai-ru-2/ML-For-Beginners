# R37-T036: Scenario rubric checker (refactor worked example)

Part of [Techniques of Machine Learning](../../README.md). Python 3 standard
library only; no model, download, GPU, or paid service. All scenarios are
FICTIONAL (simulation).

## Run
    python3 1-Introduction/4-techniques-of-ML/applied-labs/r37-t036/example.py
    python3 -m unittest discover -s 1-Introduction/4-techniques-of-ML/applied-labs/r37-t036 -p "test_*.py"

## Contract
`check_scenario(dict)` returns `{"status", "errors", "flags"}` for a scenario
with four fields: `asset`, `threat`, `control`, `residual_risk`.

| Situation | status | detail |
|-----------|--------|--------|
| a field is missing, blank or not a string | fail | `missing:<field>` |
| all fields present, control shares no keyword with the threat | review | `control_unrelated_to_threat` |
| otherwise | pass | none |

Keywords are lowercase words of 4+ letters, minus a small stopword list, with
a trailing plural "s" removed.

## Fixture and expected output
| name | asset | threat | control | result |
|------|-------|--------|---------|--------|
| complete | loan records (training data) | unauthorized access exposes records | role-based access to records | pass |
| missing_asset | (empty) | mislabeled rows degrade model | second reviewer checks labels | fail |
| unrelated_control | survey dataset | training data biased to one neighborhood | fire extinguisher in server room | review |

Expected output:

    complete: pass
    missing_asset: fail (missing:asset)
    unrelated_control: review (control_unrelated_to_threat)

## The refactor
- `baseline.py` (before): one function does field checks and the relevance
  test inline. It is frozen.
- `example.py` (after): the relevance test is extracted into
  `control_addresses_threat(threat, control)`. `check_scenario` calls it.
- `test_example.py` runs both on the fixtures and on extra variants and
  requires identical results (before/after equivalence).

## Scope and limitations
- The checker verifies structure only. A human reviewer must judge whether the
  asset, threat, control and residual risk are well explained.
- Keyword overlap is a crude heuristic: a control that shares a word with the
  threat but does not help still passes, and a good control that uses
  synonyms is flagged for review. Flagged means "look at this", not "wrong".
- Three fictional scenarios; no real systems, data, hardware, cloud service,
  or trained-model performance is involved or claimed.

## Which part of the lesson each fixture relates to
The lesson ("Pre-building tasks > Data", "Visualize your data", "Evaluate the
model") asks learners to collect data with care, watch for bias and unbalanced
data, and check for quality-degrading issues. The lesson does not use
asset/threat/control vocabulary; the mapping below is this example's framing.

| fixture | lesson section it relates to |
|---------|------------------------------|
| complete | Data > Collect data (care with sources, documenting origin) |
| missing_asset | Data > Prepare data and Evaluate the model (label quality degrades the model) |
| unrelated_control | Data > Collect data and Visualize your data (bias, unbalanced data) |
