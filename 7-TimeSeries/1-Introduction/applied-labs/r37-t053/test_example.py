import unittest
from example import split_chronological, split_by_rank


def make(n):
    return [(t, "v%d" % t) for t in range(1, n + 1)]


def sizes(r):
    return (len(r["train"]), len(r["validation"]), len(r["test"]))


SHUFFLED = [(t, "v%d" % t) for t in (7, 3, 10, 1, 5, 9, 2, 8, 4, 6)]

# Explicit expected-result table: n observations -> (train, validation, test)
EXPECTED_SIZES = {
    0: (0, 0, 0), 1: (0, 0, 1), 2: (1, 0, 1), 3: (1, 1, 1),
    5: (3, 1, 1), 10: (6, 2, 2), 20: (12, 4, 4),
}


class TestSplit(unittest.TestCase):
    def test_ten_ordered(self):
        r = split_chronological(make(10))
        self.assertEqual(sizes(r), (6, 2, 2))
        self.assertEqual([t for t, _ in r["train"]], [1, 2, 3, 4, 5, 6])
        self.assertEqual([t for t, _ in r["validation"]], [7, 8])
        self.assertEqual([t for t, _ in r["test"]], [9, 10])

    def test_shuffled_input_is_sorted_first(self):
        self.assertEqual(split_chronological(SHUFFLED), split_chronological(make(10)))

    def test_duplicate_timestamps_rejected(self):
        with self.assertRaises(ValueError):
            split_chronological([(1, "a"), (2, "b"), (2, "c")])

    def test_no_future_leakage(self):
        r = split_chronological(SHUFFLED)
        self.assertLess(max(t for t, _ in r["train"]), min(t for t, _ in r["validation"]))
        self.assertLess(max(t for t, _ in r["validation"]), min(t for t, _ in r["test"]))

    def test_matches_expected_table(self):
        for n, expected in EXPECTED_SIZES.items():
            self.assertEqual(sizes(split_chronological(make(n))), expected, "n=%d" % n)

    def test_direct_matches_independent_method(self):
        for n in range(0, 51):
            data = list(reversed(make(n)))  # identical, unsorted input
            self.assertEqual(split_chronological(data), split_by_rank(data), "n=%d" % n)

    def test_input_not_modified(self):
        data = list(SHUFFLED)
        split_chronological(data)
        self.assertEqual(data, SHUFFLED)

    def test_bad_item_rejected(self):
        with self.assertRaises(TypeError):
            split_chronological([1, 2, 3])


if __name__ == "__main__":
    unittest.main()
