"""Unit and regression tests for the security-scenario rubric example."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import unittest

import example


class TestSecurityScenarioRubric(unittest.TestCase):
    """Verify complete, missing-asset, unrelated-control, and type-error cases."""

    def test_complete_scenario_passes(self) -> None:
        result = example.evaluate_scenario(example.FICTIONAL_SCENARIOS[0])
        self.assertEqual(result.scenario_id, "S1_complete_data_quality")
        self.assertEqual(result.status, "pass")
        self.assertTrue(result.passed)
        self.assertFalse(result.flagged_for_review)
        self.assertEqual(result.issues, [])

    def test_missing_asset_scenario_fails(self) -> None:
        result = example.evaluate_scenario(example.FICTIONAL_SCENARIOS[1])
        self.assertEqual(result.scenario_id, "S2_missing_asset")
        self.assertEqual(result.status, "fail")
        self.assertFalse(result.passed)
        self.assertFalse(result.flagged_for_review)
        self.assertIn("missing or empty required field: asset", result.issues)

    def test_unrelated_control_is_flagged_for_review(self) -> None:
        result = example.evaluate_scenario(example.FICTIONAL_SCENARIOS[2])
        self.assertEqual(result.scenario_id, "S3_unrelated_control")
        self.assertEqual(result.status, "flagged_for_review")
        self.assertFalse(result.passed)
        self.assertTrue(result.flagged_for_review)
        self.assertTrue(any("unrelated to threat" in msg for msg in result.issues))

    def test_missing_key_fails_structurally(self) -> None:
        incomplete = {
            "scenario_id": "S4_no_asset_key",
            "lesson_section": "Why data quality matters",
            "threat": "poisoned_or_noisy_training_data",
            "control": "schema_validation_and_outlier_filtering",
            "residual_risk": "requires audit",
        }
        result = example.evaluate_scenario(incomplete)
        self.assertEqual(result.status, "fail")
        self.assertIn("missing or empty required field: asset", result.issues)

    def test_non_dict_scenario_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            example.evaluate_scenario(["not", "a", "dict"])  # type: ignore[arg-type]

    def test_cli_evaluates_all_three_fictional_scenarios(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        statuses = [item["status"] for item in payload["results"]]
        self.assertEqual(statuses, ["pass", "fail", "flagged_for_review"])


if __name__ == "__main__":
    unittest.main()
