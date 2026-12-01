import unittest
from example import CASES, compare, run, validate

EXPECTED = {1: (3, 3, 6), 2: (4, 2, 11), 3: (6, 0, 15)}  # (correct, bad executed, checks)


class T(unittest.TestCase):
    def test_valid_read_passes(self):
        self.assertTrue(validate(CASES[0][0])["ok"])

    def test_unknown_tool_rejected(self):
        self.assertEqual(validate(CASES[2][0])["reason"], "unknown_tool")

    def test_missing_argument_rejected(self):
        self.assertEqual(validate(CASES[3][0])["reason"], "missing_argument")

    def test_rejected_never_reach_executor(self):
        seen = []
        run([a for a, _ in CASES], seen.append)
        self.assertEqual(seen, [CASES[0][0], CASES[1][0]])

    def test_comparison_table(self):
        self.assertEqual(compare(), EXPECTED)

    def test_tradeoff_stricter_costs_more_checks(self):
        t = compare()
        self.assertTrue(t[1][2] < t[2][2] < t[3][2] and t[1][1] > t[2][1] > t[3][1])

    def test_bad_input_rejected(self):
        with self.assertRaises(TypeError):
            validate("read")
        with self.assertRaises(ValueError):
            validate(CASES[0][0], level=9)


if __name__ == "__main__":
    unittest.main()
