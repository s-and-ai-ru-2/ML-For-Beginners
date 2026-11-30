import unittest
from example import preflight


class TestPreflight(unittest.TestCase):
    def test_main_example(self):
        r = preflight("one two three four", 3)
        self.assertEqual(r["retained"], ["one", "two", "three"])
        self.assertEqual(r["removed"], 1)
        self.assertTrue(r["truncated"])

    def test_exact_boundary_not_truncated(self):
        r = preflight("one two three", 3)
        self.assertEqual(r["retained"], ["one", "two", "three"])
        self.assertEqual(r["removed"], 0)
        self.assertFalse(r["truncated"])

    def test_under_budget(self):
        r = preflight("one", 3)
        self.assertEqual(r["retained"], ["one"])
        self.assertFalse(r["truncated"])

    def test_empty_input(self):
        r = preflight("", 3)
        self.assertEqual(r["retained"], [])
        self.assertEqual(r["removed"], 0)

    def test_whitespace_only(self):
        self.assertEqual(preflight("   ", 3)["retained"], [])

    def test_zero_budget(self):
        r = preflight("one two", 0)
        self.assertEqual(r["retained"], [])
        self.assertEqual(r["removed"], 2)

    def test_negative_budget_rejected(self):
        with self.assertRaises(ValueError):
            preflight("one two", -1)

    def test_non_integer_budget_rejected(self):
        for bad in ("3", 2.5, None, True):
            with self.assertRaises(TypeError):
                preflight("one two", bad)

    def test_non_string_text_rejected(self):
        with self.assertRaises(TypeError):
            preflight(None, 3)


if __name__ == "__main__":
    unittest.main()
