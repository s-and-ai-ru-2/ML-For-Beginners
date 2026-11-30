import os
import subprocess
import sys
import unittest

import baseline
import example

HERE = os.path.dirname(os.path.abspath(__file__))

GOOD = example.FIXTURES["complete"]

VARIANTS = [
    {},
    {"asset": "   ", "threat": "x", "control": "y", "residual_risk": "z"},
    dict(GOOD, asset=5),
    dict(GOOD, extra="ignored"),
    {"asset": "A", "threat": "Data could leak", "control": "Staff could review",
     "residual_risk": "r"},
    {"asset": "A", "threat": "Data loss via bug", "control": "Fix bug now",
     "residual_risk": "r"},
    dict(GOOD, control="Encrypt backups nightly"),
    dict(GOOD, residual_risk=""),
]


class TestNormal(unittest.TestCase):
    def test_complete_scenario_passes(self):
        r = example.check_scenario(example.FIXTURES["complete"])
        self.assertEqual(r, {"status": "pass", "errors": [], "flags": []})

    def test_scenario_without_asset_fails(self):
        r = example.check_scenario(example.FIXTURES["missing_asset"])
        self.assertEqual(r["status"], "fail")
        self.assertEqual(r["errors"], ["missing:asset"])

    def test_unrelated_control_flagged_for_review(self):
        r = example.check_scenario(example.FIXTURES["unrelated_control"])
        self.assertEqual(r["status"], "review")
        self.assertEqual(r["flags"], ["control_unrelated_to_threat"])
        self.assertEqual(r["errors"], [])

    def test_cli_output_matches_readme(self):
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True).stdout
        self.assertEqual(out, (
            "complete: pass\n"
            "missing_asset: fail (missing:asset)\n"
            "unrelated_control: review (control_unrelated_to_threat)\n"))


class TestBoundary(unittest.TestCase):
    def test_whitespace_only_asset_fails(self):
        r = example.check_scenario(dict(GOOD, asset="   "))
        self.assertEqual((r["status"], r["errors"]), ("fail", ["missing:asset"]))

    def test_all_fields_missing_lists_every_field_in_order(self):
        r = example.check_scenario({})
        self.assertEqual(r["errors"], [
            "missing:asset", "missing:threat",
            "missing:control", "missing:residual_risk"])

    def test_non_string_field_fails(self):
        r = example.check_scenario(dict(GOOD, asset=5))
        self.assertEqual((r["status"], r["errors"]), ("fail", ["missing:asset"]))

    def test_extra_keys_are_ignored(self):
        r = example.check_scenario(dict(GOOD, note="anything"))
        self.assertEqual(r["status"], "pass")

    def test_stopword_only_overlap_is_not_relevance(self):
        s = {"asset": "A", "threat": "Data could leak",
             "control": "Staff could review", "residual_risk": "r"}
        self.assertEqual(example.check_scenario(s)["status"], "review")

    def test_short_word_overlap_is_not_relevance(self):
        s = {"asset": "A", "threat": "Data loss via bug",
             "control": "Fix bug now", "residual_risk": "r"}
        self.assertEqual(example.check_scenario(s)["status"], "review")

    def test_errors_take_precedence_and_skip_relevance_flag(self):
        s = dict(example.FIXTURES["unrelated_control"], asset="")
        r = example.check_scenario(s)
        self.assertEqual(r["status"], "fail")
        self.assertEqual(r["flags"], [])


class TestFailure(unittest.TestCase):
    def test_non_dict_input_fails_instead_of_crashing(self):
        for bad in (None, [], "text", 42):
            r = example.check_scenario(bad)
            self.assertEqual(r["status"], "fail")
            self.assertEqual(len(r["errors"]), 4)


class TestRefactorEquivalence(unittest.TestCase):
    def test_fixtures_identical_before_and_after(self):
        for name, s in example.FIXTURES.items():
            with self.subTest(name=name):
                self.assertEqual(example.check_scenario(s),
                                 baseline.check_scenario(s))

    def test_variants_identical_before_and_after(self):
        for i, s in enumerate(VARIANTS):
            with self.subTest(variant=i):
                self.assertEqual(example.check_scenario(s),
                                 baseline.check_scenario(s))

    def test_responsibility_was_extracted(self):
        self.assertTrue(hasattr(example, "control_addresses_threat"))
        self.assertFalse(hasattr(baseline, "control_addresses_threat"))
        self.assertTrue(example.control_addresses_threat(
            GOOD["threat"], GOOD["control"]))
        self.assertFalse(example.control_addresses_threat(
            "Biased training data", "Fire extinguisher"))


if __name__ == "__main__":
    unittest.main()
