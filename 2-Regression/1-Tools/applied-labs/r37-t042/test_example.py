"""
Tests for R37-T042: Typed tool dispatch — compare two approaches.

Tests normal operations, error handling, and cross-approach comparison.
"""
import json
import unittest
from example import dispatch_tool, lookup_expected, EXPECTED_RESULTS


class TestDispatchTool(unittest.TestCase):
    """Test the direct dispatch approach."""

    def test_add(self):
        """add(2,3) → 5"""
        result = dispatch_tool('{"tool": "add", "a": 2, "b": 3}')
        self.assertEqual(result, {"result": 5})

    def test_multiply(self):
        """multiply(2,3) → 6"""
        result = dispatch_tool('{"tool": "multiply", "a": 2, "b": 3}')
        self.assertEqual(result, {"result": 6})

    def test_unknown_tool(self):
        """Unknown tool returns a structured error."""
        result = dispatch_tool('{"tool": "divide", "a": 2, "b": 3}')
        self.assertIn("error", result)
        self.assertEqual(result["code"], "UNKNOWN_TOOL")
        self.assertNotIn("result", result)

    def test_string_argument_a(self):
        """String 'a' argument returns a structured error."""
        result = dispatch_tool('{"tool": "add", "a": "x", "b": 3}')
        self.assertIn("error", result)
        self.assertEqual(result["code"], "INVALID_ARGUMENT")
        self.assertNotIn("result", result)

    def test_string_argument_b(self):
        """String 'b' argument returns a structured error."""
        result = dispatch_tool('{"tool": "multiply", "a": 2, "b": "y"}')
        self.assertIn("error", result)
        self.assertEqual(result["code"], "INVALID_ARGUMENT")

    def test_failed_call_cannot_execute_another(self):
        """
        A failed call returns a structured error dict — it does NOT
        fall back to executing any other tool.
        """
        result = dispatch_tool('{"tool": "unknown", "a": 1, "b": 2}')
        # The result is an error dict, not a successful dispatch of a fallback
        self.assertIn("error", result)
        self.assertNotIn("result", result)

    def test_invalid_json(self):
        """Invalid JSON input returns a parse error."""
        result = dispatch_tool("not json")
        self.assertIn("error", result)
        self.assertEqual(result["code"], "PARSE_ERROR")

    def test_add_zero(self):
        """add(0,0) → 0"""
        result = dispatch_tool('{"tool": "add", "a": 0, "b": 0}')
        self.assertEqual(result, {"result": 0})

    def test_add_negative(self):
        """add(-1,1) → 0"""
        result = dispatch_tool('{"tool": "add", "a": -1, "b": 1}')
        self.assertEqual(result, {"result": 0})


class TestCompareApproaches(unittest.TestCase):
    """Compare the direct dispatch with the expected-result table."""

    def test_all_table_entries_match_dispatch(self):
        """
        For every entry in the expected-result table, verify that the
        direct dispatch produces the same answer.
        """
        for (tool, a, b), expected in EXPECTED_RESULTS.items():
            with self.subTest(tool=tool, a=a, b=b):
                request = json.dumps({"tool": tool, "a": a, "b": b})
                dispatch_result = dispatch_tool(request)
                table_result = lookup_expected(tool, a, b)
                self.assertEqual(dispatch_result["result"], expected)
                self.assertEqual(table_result["result"], expected)
                self.assertEqual(dispatch_result["result"], table_result["result"])


class TestDeliberateFailure(unittest.TestCase):
    """Verify that a wrong result makes the test fail."""

    def test_correct_result_not_wrong(self):
        """
        If add(2,3) returned 6 instead of 5, this assertion would fail.
        This proves the tests catch incorrect implementations.
        """
        result = dispatch_tool('{"tool": "add", "a": 2, "b": 3}')
        self.assertNotEqual(result["result"], 6)  # 6 would be wrong
        self.assertEqual(result["result"], 5)      # 5 is correct


if __name__ == "__main__":
    unittest.main()
