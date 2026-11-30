"""BASELINE (before refactor): everything inside one function.

Frozen reference used by test_example.py to prove the refactored example.py
behaves identically. Do not change it.
"""
import re

FIELDS = ("asset", "threat", "control", "residual_risk")
STOPWORDS = frozenset({
    "that", "with", "this", "from", "into", "could", "would", "their",
    "there", "than", "which", "only", "each", "still", "toward", "about",
    "other", "when", "where", "also", "have", "been", "were", "will", "your",
})


def check_scenario(scenario):
    if not isinstance(scenario, dict):
        scenario = {}
    errors = []
    flags = []
    for f in FIELDS:
        v = scenario.get(f)
        if not isinstance(v, str) or not v.strip():
            errors.append("missing:" + f)
    if not errors:
        t = {w[:-1] if w.endswith("s") and not w.endswith("ss") else w
             for w in re.findall(r"[a-z]+", scenario["threat"].lower())
             if len(w) >= 4 and w not in STOPWORDS}
        c = {w[:-1] if w.endswith("s") and not w.endswith("ss") else w
             for w in re.findall(r"[a-z]+", scenario["control"].lower())
             if len(w) >= 4 and w not in STOPWORDS}
        if not (t & c):
            flags.append("control_unrelated_to_threat")
    status = "fail" if errors else ("review" if flags else "pass")
    return {"status": status, "errors": errors, "flags": flags}
