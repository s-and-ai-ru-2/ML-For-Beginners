import unittest
from example import SCENARIOS, check
S0 = SCENARIOS[0]


def expected(trace):  # independent rule: verdict implied by the recorded trace
    if not trace[0]["ok"]:
        return "fail"
    return "pass" if trace[1]["ok"] else "review"


class T(unittest.TestCase):
    def test_complete_scenarios_pass(self):
        for s in SCENARIOS:
            self.assertEqual(check(s)["verdict"], "pass")

    def test_missing_asset_fails(self):
        r = check({**S0, "asset": " "})
        self.assertEqual(r["verdict"], "fail")
        self.assertEqual(r["trace"][0]["missing"], ["asset"])

    def test_unrelated_control_flagged(self):
        self.assertEqual(check({**S0, "control": "weekly team lunch"})["verdict"], "review")

    def test_unknown_threat_flagged(self):
        self.assertEqual(check({**S0, "threat": "solar flare"})["verdict"], "review")

    def test_trace_matches_verdict(self):
        cases = SCENARIOS + [{**S0, "asset": ""}, {**S0, "control": "lunch"}]
        for s in cases:
            r = check(s)
            self.assertEqual(r["verdict"], expected(r["trace"]))
            self.assertEqual([t["step"] for t in r["trace"]], ["completeness", "control_relevance"])

    def test_bad_input_rejected(self):
        with self.assertRaises(TypeError):
            check("text")


if __name__ == "__main__":
    unittest.main()
