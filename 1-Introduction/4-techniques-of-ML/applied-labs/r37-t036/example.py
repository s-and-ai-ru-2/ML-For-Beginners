"""R37-T036: structural rubric checker for asset/threat/control/residual-risk
scenarios (AFTER refactor).

Local, deterministic, standard library only. Scenarios are FICTIONAL.

Contract (same as baseline.py):
  check_scenario(dict) -> {"status": "pass"|"fail"|"review",
                           "errors": [...], "flags": [...]}
  - a missing, blank or non-string field  -> "fail", error "missing:<field>"
  - all fields present but the control shares no keyword with the threat
                                          -> "review", flag
                                             "control_unrelated_to_threat"
  - otherwise                             -> "pass"

The checker verifies STRUCTURE only. It cannot judge whether an explanation is
good: that is for a human reviewer. The keyword overlap is a crude heuristic.
"""
import re

FIELDS = ("asset", "threat", "control", "residual_risk")
STOPWORDS = frozenset({
    "that", "with", "this", "from", "into", "could", "would", "their",
    "there", "than", "which", "only", "each", "still", "toward", "about",
    "other", "when", "where", "also", "have", "been", "were", "will", "your",
})

# FICTIONAL scenarios (simulation): hand-written, no real systems or data.
FIXTURES = {
    "complete": {
        "asset": "Fictional library loan records used as training data",
        "threat": "Unauthorized access to loan records exposes borrower data",
        "control": "Role-based access restricts who can read loan records",
        "residual_risk": "Authorised staff could still misuse their access",
    },
    "missing_asset": {
        "asset": "",
        "threat": "Mislabeled rows silently degrade the trained model",
        "control": "A second reviewer checks labels before training",
        "residual_risk": "Reviewers may share the same blind spots",
    },
    "unrelated_control": {
        "asset": "Fictional survey dataset about neighborhood transport",
        "threat": "Training data is biased toward one neighborhood",
        "control": "Install a fire extinguisher in the server room",
        "residual_risk": "Other neighborhoods stay under-represented",
    },
}


def _keywords(text):
    words = re.findall(r"[a-z]+", text.lower())
    return {w[:-1] if w.endswith("s") and not w.endswith("ss") else w
            for w in words if len(w) >= 4 and w not in STOPWORDS}


def control_addresses_threat(threat, control):
    """Extracted responsibility: does the control share a keyword with the threat?"""
    return bool(_keywords(threat) & _keywords(control))


def check_scenario(scenario):
    if not isinstance(scenario, dict):
        scenario = {}
    errors = []
    flags = []
    for f in FIELDS:
        v = scenario.get(f)
        if not isinstance(v, str) or not v.strip():
            errors.append("missing:" + f)
    if not errors and not control_addresses_threat(
            scenario["threat"], scenario["control"]):
        flags.append("control_unrelated_to_threat")
    status = "fail" if errors else ("review" if flags else "pass")
    return {"status": status, "errors": errors, "flags": flags}


def main():
    for name, scenario in FIXTURES.items():
        r = check_scenario(scenario)
        detail = r["errors"] + r["flags"]
        suffix = " (" + ", ".join(detail) + ")" if detail else ""
        print(f"{name}: {r['status']}{suffix}")


if __name__ == "__main__":
    main()
