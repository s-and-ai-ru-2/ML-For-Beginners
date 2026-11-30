"""Security-scenario structural rubric checker for Introduction to ML (R37-T060).

Evaluates fictional ML scenarios encoded with asset, threat, control, and
residual_risk fields. The checker verifies only the stated structural rubric
(required fields and threat-control alignment); human review judges the
quality of the explanation. Uses only the Python 3 standard library.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import Any, Sequence

REQUIRED_FIELDS = (
    "scenario_id",
    "lesson_section",
    "asset",
    "threat",
    "control",
    "residual_risk",
)

THREAT_ALLOWED_CONTROLS: dict[str, tuple[str, ...]] = {
    "poisoned_or_noisy_training_data": (
        "schema_validation_and_outlier_filtering",
        "provenance_checks_and_deduplication",
    ),
    "fake_news_classifier_evasion": (
        "adversarial_text_normalization",
        "human_moderation_escalation",
    ),
    "unauthorized_access_to_patient_records": (
        "role_based_access_control_and_encryption",
        "audit_logging_and_least_privilege",
    ),
}

RUBRIC_SCOPE_NOTE = (
    "structural rubric only (required fields and threat-control mapping); "
    "human review judges explanation quality"
)


@dataclass(frozen=True)
class RubricResult:
    """Structural evaluation result for one fictional security scenario."""

    scenario_id: str
    status: str  # "pass", "fail", or "flagged_for_review"
    passed: bool
    flagged_for_review: bool
    issues: list[str]
    scope_note: str


def evaluate_scenario(scenario: dict[str, Any]) -> RubricResult:
    """Check one scenario dict against the structural security rubric."""
    if not isinstance(scenario, dict):
        raise TypeError("scenario must be a dict")

    scenario_id = str(scenario.get("scenario_id") or "unknown")
    missing_fields: list[str] = []
    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            missing_fields.append(field)

    if missing_fields:
        return RubricResult(
            scenario_id=scenario_id,
            status="fail",
            passed=False,
            flagged_for_review=False,
            issues=[f"missing or empty required field: {f}" for f in missing_fields],
            scope_note=RUBRIC_SCOPE_NOTE,
        )

    threat = scenario["threat"].strip()
    control = scenario["control"].strip()
    allowed_controls = THREAT_ALLOWED_CONTROLS.get(threat, ())

    if control not in allowed_controls:
        return RubricResult(
            scenario_id=scenario_id,
            status="flagged_for_review",
            passed=False,
            flagged_for_review=True,
            issues=[
                f"control {control!r} is unrelated to threat {threat!r}; flagged for human review"
            ],
            scope_note=RUBRIC_SCOPE_NOTE,
        )

    return RubricResult(
        scenario_id=scenario_id,
        status="pass",
        passed=True,
        flagged_for_review=False,
        issues=[],
        scope_note=RUBRIC_SCOPE_NOTE,
    )


def evaluate_scenarios(scenarios: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Evaluate a sequence of fictional scenarios and return dict summaries."""
    return [asdict(evaluate_scenario(s)) for s in scenarios]


FICTIONAL_SCENARIOS: list[dict[str, str]] = [
    {
        "scenario_id": "S1_complete_data_quality",
        "lesson_section": "Why data quality matters",
        "asset": "training dataset for classical ML",
        "threat": "poisoned_or_noisy_training_data",
        "control": "schema_validation_and_outlier_filtering",
        "residual_risk": "subtle label drift may still require periodic human audit",
    },
    {
        "scenario_id": "S2_missing_asset",
        "lesson_section": "Examples of applied ML",
        "asset": "",
        "threat": "fake_news_classifier_evasion",
        "control": "adversarial_text_normalization",
        "residual_risk": "novel paraphrasing can still bypass static normalization",
    },
    {
        "scenario_id": "S3_unrelated_control",
        "lesson_section": "Examples of applied ML",
        "asset": "patient medical history predictions",
        "threat": "unauthorized_access_to_patient_records",
        "control": "increase_chart_font_size",
        "residual_risk": "unencrypted records remain exposed without access controls",
    },
]


def main() -> int:
    """Evaluate the three fictional scenarios and print deterministic JSON."""
    report = {
        "note": "fictional teaching scenarios; structural rubric check only (human review judges explanations)",
        "results": evaluate_scenarios(FICTIONAL_SCENARIOS),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
