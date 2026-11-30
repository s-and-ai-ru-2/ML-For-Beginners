# Applied Lab R37-T046: Security-Scenario Rubric (History of ML)

## Connection to Lesson
This local example extends [History of machine learning](../../README.md) by connecting three historical eras—**1956–1974 (ELIZA)**, **1980s Expert Systems**, and **Modern ML ("Now")**—to structured risk analysis (`asset`, `threat`, `control`, `residual_risk`).

Just as the lesson contrasts *scruffy* vs. *neat* AI and highlights the limits of the Turing Test ("Chinese room" critique—syntactic rule-following without real understanding), this example separates **scenario evidence** (all four required fields present and non-empty) and **structural threat–control overlap** from **control rationale**:
- **Scenario evidence:** Checked deterministically by verifying that `asset`, `threat`, `control`, and `residual_risk` are non-empty strings.
- **Control rationale:** Checked only heuristically via keyword overlap (`check_control_threat_alignment`); whether a control actually mitigates a threat in practice requires domain reasoning.
- **Limits of automated grading:** Syntactic/lexical checks cannot evaluate explanation quality or real-world residual risk, so `requires_human_review` is always `True` and human review judges the explanation.

## Prerequisite Tools & Scope Limitations
- **Prerequisite tools:** Python 3 standard library only (`json`, `re`, `unittest`) and a local checkout; no external packages, model downloads, GPU, or cloud/network calls.
- **Simulated inputs:** All three scenarios in `FIXTURE_SCENARIOS` are **fictional local fixtures** (simulated grading inputs).
- **Simplifications stop here:** `check_control_threat_alignment()` uses deterministic token overlap after stopword filtering; it cannot judge semantic adequacy of a control, detect synonym matches without shared tokens, or verify trained-model/hardware behavior.

## Refactoring Focus
- `evaluate_scenario_baseline()` implements the initial monolithic check.
- `evaluate_scenario()` extracts `check_control_threat_alignment(threat, control)` as a named responsibility while preserving the exact output contract.
- `test_baseline_and_refactored_equivalence_on_fixture` and `test_baseline_and_refactored_equivalence_on_variants` prove identical outputs before and after refactoring across both the fixture and boundary/failure variants.

## Exact Invocation & Expected Output

```bash
python3 1-Introduction/2-history-of-ML/applied-labs/r37-t046/example.py
```

Expected JSON output for the 3-scenario fictional fixture (`FIXTURE_SCENARIOS`):

```json
[
  {
    "id": "scenario-1-expert-systems",
    "status": "PASS",
    "missing_fields": [],
    "alignment_ok": true,
    "requires_human_review": true,
    "reason": "Structural rubric passed; human review still judges explanation quality"
  },
  {
    "id": "scenario-2-missing-asset",
    "status": "FAIL",
    "missing_fields": [
      "asset"
    ],
    "alignment_ok": false,
    "requires_human_review": true,
    "reason": "Missing or empty required field(s): asset"
  },
  {
    "id": "scenario-3-unrelated-control",
    "status": "REVIEW",
    "missing_fields": [],
    "alignment_ok": false,
    "requires_human_review": true,
    "reason": "Control appears unrelated to the named threat; flagged for human review"
  }
]
```

Run unit tests:

```bash
python3 -m unittest discover -s 1-Introduction/2-history-of-ML/applied-labs/r37-t046 -p "test_*.py"
```
