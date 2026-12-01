"""Scenario rubric checker. SIMULATION: checks structure only; a human judges the explanation."""
FIELDS = ("asset", "threat", "control", "residual_risk")
# Teaching approximation: control keywords that address each threat.
RELATED = {"data poisoning": ("validation", "provenance"),
           "model theft": ("rate limit", "access control"),
           "prompt leakage": ("redaction", "filter")}
SCENARIOS = [
    {"asset": "customer churn model", "threat": "data poisoning",
     "control": "input validation and data provenance checks",
     "residual_risk": "subtle poisoned samples may still pass validation"},
    {"asset": "triage model weights", "threat": "model theft",
     "control": "rate limit on the prediction API",
     "residual_risk": "slow extraction below the rate limit"},
    {"asset": "chatbot system prompt", "threat": "prompt leakage",
     "control": "output redaction filter",
     "residual_risk": "paraphrased leaks evade the filter"},
]


def check(s):
    if not isinstance(s, dict):
        raise TypeError("scenario must be a dict")
    missing = [f for f in FIELDS if not str(s.get(f, "")).strip()]
    trace = [{"step": "completeness", "missing": missing, "ok": not missing}]
    related = not missing and any(k in s["control"].lower() for k in RELATED.get(s["threat"].lower(), ()))
    trace.append({"step": "control_relevance", "ok": related})
    verdict = "fail" if missing else "pass" if related else "review"
    return {"verdict": verdict, "trace": trace}


if __name__ == "__main__":
    for s in SCENARIOS:
        print(s["asset"], "->", check(s)["verdict"])
