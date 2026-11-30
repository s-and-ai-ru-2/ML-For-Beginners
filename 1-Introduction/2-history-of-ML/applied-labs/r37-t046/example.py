"""R37-T046: Security-scenario rubric checker tied to History of ML.

Implements a structural rubric checker for fictional scenarios tied to
sections of ``1-Introduction/2-history-of-ML/README.md``.

Demonstrates refactoring a baseline implementation by extracting a named
responsibility (``check_control_threat_alignment``) while preserving the
exact output contract.
"""

from __future__ import annotations

import json
import re
from typing import Dict, List, Mapping, Sequence, Tuple

REQUIRED_FIELDS: Tuple[str, ...] = (
    "asset",
    "threat",
    "control",
    "residual_risk",
)

STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "in",
        "into",
        "is",
        "it",
        "of",
        "on",
        "or",
        "the",
        "to",
        "with",
        "via",
    }
)

# Three fictional scenarios tied to sections in 1-Introduction/2-history-of-ML/README.md
FIXTURE_SCENARIOS: List[Dict[str, str]] = [
    {
        "id": "scenario-1-expert-systems",
        "lesson_section": "1980s Expert systems",
        "asset": "Medical diagnosis rule base and inference engine",
        "threat": "Unauthorized rule tampering corrupts deduced facts",
        "control": "Cryptographic rule signing and audit log for rule updates",
        "residual_risk": "Approved but flawed clinical rules still require human review",
    },
    {
        "id": "scenario-2-missing-asset",
        "lesson_section": "1956 - 1974: The golden years (ELIZA)",
        "asset": "",
        "threat": "Users mistake simulated therapist responses for clinical advice",
        "control": "Display clear simulated-bot disclaimer before each session",
        "residual_risk": "Users may still over-trust responses despite disclaimer",
    },
    {
        "id": "scenario-3-unrelated-control",
        "lesson_section": "Now (Modern ML and human-rights risks)",
        "asset": "Public-facing sentiment classification dataset",
        "threat": "Privacy leakage of personal records in training data",
        "control": "Install uninterruptible power supply in server closet",
        "residual_risk": "Personal records remain exposed to membership inference",
    },
]


def _tokenize(text: str) -> set:
    tokens = set(re.findall(r"[a-z0-9]+", text.lower()))
    return {t for t in tokens if len(t) > 2 and t not in STOPWORDS}


def check_control_threat_alignment(threat: str, control: str) -> bool:
    """Check whether the control shares meaningful domain terms with the threat.

    This is a purely structural/lexical heuristic (not semantic understanding):
    it flags controls that have zero meaningful token overlap with the named threat
    for human review.
    """
    threat_tokens = _tokenize(threat)
    control_tokens = _tokenize(control)
    return bool(threat_tokens & control_tokens)


def evaluate_scenario_baseline(scenario: Mapping[str, object]) -> Dict[str, object]:
    """Monolithic baseline rubric checker prior to extracting alignment check."""
    missing: List[str] = []
    for field in REQUIRED_FIELDS:
        val = scenario.get(field)
        if not isinstance(val, str) or not val.strip():
            missing.append(field)

    if missing:
        return {
            "id": str(scenario.get("id", "unknown")),
            "status": "FAIL",
            "missing_fields": missing,
            "alignment_ok": False,
            "requires_human_review": True,
            "reason": f"Missing or empty required field(s): {', '.join(missing)}",
        }

    threat_tokens = _tokenize(str(scenario["threat"]))
    control_tokens = _tokenize(str(scenario["control"]))
    aligned = bool(threat_tokens & control_tokens)

    if not aligned:
        return {
            "id": str(scenario.get("id", "unknown")),
            "status": "REVIEW",
            "missing_fields": [],
            "alignment_ok": False,
            "requires_human_review": True,
            "reason": "Control appears unrelated to the named threat; flagged for human review",
        }

    return {
        "id": str(scenario.get("id", "unknown")),
        "status": "PASS",
        "missing_fields": [],
        "alignment_ok": True,
        "requires_human_review": True,
        "reason": "Structural rubric passed; human review still judges explanation quality",
    }


def evaluate_scenario(scenario: Mapping[str, object]) -> Dict[str, object]:
    """Refactored rubric checker delegating alignment to ``check_control_threat_alignment``."""
    missing: List[str] = []
    for field in REQUIRED_FIELDS:
        val = scenario.get(field)
        if not isinstance(val, str) or not val.strip():
            missing.append(field)
    scenario_id = str(scenario.get("id", "unknown"))

    if missing:
        return {
            "id": scenario_id,
            "status": "FAIL",
            "missing_fields": missing,
            "alignment_ok": False,
            "requires_human_review": True,
            "reason": f"Missing or empty required field(s): {', '.join(missing)}",
        }

    aligned = check_control_threat_alignment(
        str(scenario["threat"]),
        str(scenario["control"]),
    )
    if not aligned:
        return {
            "id": scenario_id,
            "status": "REVIEW",
            "missing_fields": [],
            "alignment_ok": False,
            "requires_human_review": True,
            "reason": "Control appears unrelated to the named threat; flagged for human review",
        }

    return {
        "id": scenario_id,
        "status": "PASS",
        "missing_fields": [],
        "alignment_ok": True,
        "requires_human_review": True,
        "reason": "Structural rubric passed; human review still judges explanation quality",
    }


def evaluate_fixture(
    scenarios: Sequence[Mapping[str, object]] = FIXTURE_SCENARIOS,
) -> List[Dict[str, object]]:
    """Evaluate a sequence of scenarios using the refactored rubric checker."""
    return [evaluate_scenario(item) for item in scenarios]


if __name__ == "__main__":
    print(json.dumps(evaluate_fixture(), indent=2))
