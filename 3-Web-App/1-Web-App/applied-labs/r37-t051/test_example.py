import unittest
from example import dispatch, dispatch_json


class TestDispatch(unittest.TestCase):
    def test_add(self):
        self.assertEqual(dispatch({"tool": "add", "arguments": {"a": 2, "b": 3}}),
                         {"ok": True, "result": 5})

    def test_multiply(self):
        self.assertEqual(dispatch({"tool": "multiply", "arguments": {"a": 2, "b": 3}}),
                         {"ok": True, "result": 6})

    def test_unknown_tool(self):
        r = dispatch({"tool": "delete", "arguments": {"a": 1, "b": 2}})
        self.assertFalse(r["ok"])
        self.assertEqual(r["error"]["code"], "unknown_tool")

    def test_string_argument(self):
        r = dispatch({"tool": "add", "arguments": {"a": "2", "b": 3}})
        self.assertFalse(r["ok"])
        self.assertEqual(r["error"]["code"], "invalid_arguments")

    def test_failed_call_runs_no_tool(self):
        calls = []
        spy = {"add": lambda a, b: calls.append("add")}
        dispatch({"tool": "add", "arguments": {"a": "x", "b": 1}}, spy)
        dispatch({"tool": "nope", "arguments": {"a": 1, "b": 1}}, spy)
        self.assertEqual(calls, [])

    def test_bad_json(self):
        self.assertIn("invalid_json", dispatch_json("{not json"))


if __name__ == "__main__":
    unittest.main()
