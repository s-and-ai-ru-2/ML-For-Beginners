import unittest

import example
from example import evaluate, evaluate_baseline

Y_TRUE = [1, 1, 0, 0]
Y_PRED = [1, 0, 1, 0]
EXPECTED = {"tp": 1, "fn": 1, "fp": 1, "tn": 1, "precision": 0.5, "recall": 0.5}


def check_fixture(fn):
    """Raise AssertionError if fn gets the fixture wrong (used to prove detection)."""
    result = fn(Y_TRUE, Y_PRED)
    assert result == EXPECTED, f"expected {EXPECTED}, got {result}"


def wrong_swapped_args(y_true, y_pred):
    """Deliberately wrong: arguments swapped, so FP and FN trade places."""
    return evaluate(y_pred, y_true)


def wrong_precision_denominator(y_true, y_pred):
    """Deliberately wrong: divides by all samples instead of TP + FP."""
    r = evaluate(y_true, y_pred)
    r["precision"] = r["tp"] / len(y_true)
    return r


class NormalCases(unittest.TestCase):
    def test_fixture_refactored(self):
        self.assertEqual(evaluate(Y_TRUE, Y_PRED), EXPECTED)

    def test_fixture_baseline(self):
        self.assertEqual(evaluate_baseline(Y_TRUE, Y_PRED), EXPECTED)

    def test_before_after_equivalence(self):
        cases = [
            (Y_TRUE, Y_PRED),
            ([1, 1, 1, 1], [1, 1, 1, 1]),
            ([0, 0, 0], [1, 1, 1]),
            ([1, 0, 1, 0, 1], [0, 0, 1, 1, 1]),
            ([], []),
        ]
        for t, p in cases:
            with self.subTest(y_true=t, y_pred=p):
                self.assertEqual(evaluate(t, p), evaluate_baseline(t, p))


class BoundaryCases(unittest.TestCase):
    def test_no_positive_predictions_precision_zero(self):
        r = evaluate([1, 1, 0, 0], [0, 0, 0, 0])
        self.assertEqual((r["tp"], r["fn"], r["fp"], r["tn"]), (0, 2, 0, 2))
        self.assertEqual(r["precision"], 0.0)
        self.assertEqual(r["recall"], 0.0)

    def test_no_positive_true_labels_recall_zero(self):
        r = evaluate([0, 0], [1, 0])
        self.assertEqual(r["recall"], 0.0)
        self.assertEqual(r["precision"], 0.0)

    def test_perfect_classifier(self):
        r = evaluate([1, 0, 1], [1, 0, 1])
        self.assertEqual((r["precision"], r["recall"]), (1.0, 1.0))

    def test_argument_order_matters(self):
        r = evaluate([1, 1, 1, 0], [1, 0, 0, 0])
        self.assertEqual((r["fn"], r["fp"]), (2, 0))
        swapped = evaluate([1, 0, 0, 0], [1, 1, 1, 0])
        self.assertEqual((swapped["fn"], swapped["fp"]), (0, 2))

    def test_policy_lives_in_one_place(self):
        self.assertEqual(example.safe_ratio(1, 0), example.ZERO_DENOMINATOR_VALUE)
        self.assertEqual(example.safe_ratio(1, 2), 0.5)


class FailureCases(unittest.TestCase):
    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            evaluate([1, 0], [1])

    def test_non_binary_label(self):
        with self.assertRaises(ValueError):
            evaluate([1, 2], [1, 0])


class WrongResultsAreCaught(unittest.TestCase):
    """A deliberate wrong result must make the fixture check fail."""

    def test_correct_implementations_pass_check(self):
        check_fixture(evaluate)
        check_fixture(evaluate_baseline)

    def test_swapped_arguments_not_caught_by_symmetric_fixture(self):
        # Limitation: the main fixture has FP == FN, so swapped arguments
        # still pass it. An asymmetric case is needed to catch that bug.
        check_fixture(wrong_swapped_args)

    def test_swapped_arguments_caught_by_asymmetric_case(self):
        good = evaluate([1, 1, 1, 0], [1, 0, 0, 0])
        bad = wrong_swapped_args([1, 1, 1, 0], [1, 0, 0, 0])
        self.assertNotEqual(good, bad)

    def test_wrong_denominator_detected(self):
        with self.assertRaises(AssertionError):
            check_fixture(wrong_precision_denominator)


if __name__ == "__main__":
    unittest.main()
