"""Unit tests for R37-T046 security-scenario rubric checker."""

import unittest

from example import (
    FIXTURE_SCENARIOS,
    check_control_threat_alignment,
    evaluate_fixture,
    evaluate_scenario,
    evaluate_scenario_baseline,
)


class TestSecurityScenarioRubric(unittest.TestCase):
    def test_complete_scenario_passes(self) -> None:
        result = evaluate_scenario(FIXTURE_SCENARIOS[0])
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["missing_fields"], [])
        self.assertTrue(result["alignment_ok"])
        self.assertTrue(result["requires_human_review"])

    def test_missing_asset_fails(self) -> None:
        result = evaluate_scenario(FIXTURE_SCENARIOS[1])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["missing_fields"], ["asset"])
        self.assertFalse(result["alignment_ok"])

    def test_unrelated_control_flagged_for_review(self) -> None:
        result = evaluate_scenario(FIXTURE_SCENARIOS[2])
        self.assertEqual(result["status"], "REVIEW")
        self.assertEqual(result["missing_fields"], [])
        self.assertFalse(result["alignment_ok"])
        self.assertTrue(result["requires_human_review"])

    def test_extracted_alignment_responsibility(self) -> None:
        self.assertTrue(
            check_control_threat_alignment(
                "Unauthorized rule tampering",
                "Cryptographic rule signing",
            )
        )
        self.assertFalse(
            check_control_threat_alignment(
                "Privacy leakage of personal records",
                "Install uninterruptible power supply",
            )
        )

    def test_baseline_and_refactored_equivalence_on_fixture(self) -> None:
        baseline_results = [evaluate_scenario_baseline(s) for s in FIXTURE_SCENARIOS]
        refactored_results = evaluate_fixture(FIXTURE_SCENARIOS)
        self.assertEqual(baseline_results, refactored_results)

    def test_baseline_and_refactored_equivalence_on_variants(self) -> None:
        variants = [
            {
                "id": "variant-missing-key",
                "threat": "Model poisoning",
                "control": "Validate poisoning checks",
                "residual_risk": "Residual trigger risk",
            },
            {
                "id": "variant-case-punctuation",
                "asset": "Inference API",
                "threat": "Prompt-injection attacks!",
                "control": "Filter prompt/injection tokens",
                "residual_risk": "Novel paraphrases require manual audit",
            },
            {
                "id": "variant-stopword-only-overlap",
                "asset": "Feature store",
                "threat": "Drift in data for model",
                "control": "Rotate key for backup",
                "residual_risk": "Drift remains unmonitored",
            },
        ]
        for scenario in variants:
            self.assertEqual(
                evaluate_scenario_baseline(scenario),
                evaluate_scenario(scenario),
            )

    def test_boundary_whitespace_and_missing_key_fail(self) -> None:
        whitespace_scenario = {
            "id": "boundary-whitespace",
            "asset": "   ",
            "threat": "Model poisoning",
            "control": "Validate poisoning checks",
            "residual_risk": "Novel triggers may evade checks",
        }
        result = evaluate_scenario(whitespace_scenario)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["missing_fields"], ["asset"])

        missing_key_scenario = {
            "id": "failure-missing-key",
            "threat": "Model poisoning",
            "control": "Validate poisoning checks",
            "residual_risk": "Novel triggers may evade checks",
        }
        missing_result = evaluate_scenario(missing_key_scenario)
        self.assertEqual(missing_result["status"], "FAIL")
        self.assertEqual(missing_result["missing_fields"], ["asset"])


if __name__ == "__main__":
    unittest.main()
