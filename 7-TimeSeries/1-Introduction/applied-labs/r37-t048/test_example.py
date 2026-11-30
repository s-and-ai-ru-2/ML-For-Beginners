"""Unit tests for R37-T048 chronological evaluation split."""

from datetime import datetime
import unittest

from example import (
    build_ten_point_fixture,
    chronological_split,
    demonstrate_failure_and_recovery,
)


class TestChronologicalSplit(unittest.TestCase):
    def test_ten_ordered_observations_yield_6_2_2(self) -> None:
        split = chronological_split(build_ten_point_fixture(shuffled=False))
        self.assertEqual(len(split["train"]), 6)
        self.assertEqual(len(split["validation"]), 2)
        self.assertEqual(len(split["test"]), 2)

        ordered = split["train"] + split["validation"] + split["test"]
        parsed_times = [datetime.fromisoformat(str(item["timestamp"])) for item in ordered]
        self.assertEqual(parsed_times, sorted(parsed_times))
        self.assertEqual(len(set(parsed_times)), 10)
        self.assertLess(parsed_times[5], parsed_times[6])
        self.assertLess(parsed_times[7], parsed_times[8])

    def test_shuffled_input_is_sorted_first(self) -> None:
        ordered_split = chronological_split(build_ten_point_fixture(shuffled=False))
        shuffled_split = chronological_split(build_ten_point_fixture(shuffled=True))
        self.assertEqual(ordered_split, shuffled_split)

    def test_boundary_five_observations_yield_3_1_1(self) -> None:
        five = build_ten_point_fixture(shuffled=False)[:5]
        split = chronological_split(five)
        self.assertEqual(len(split["train"]), 3)
        self.assertEqual(len(split["validation"]), 1)
        self.assertEqual(len(split["test"]), 1)

    def test_duplicate_timestamps_rejected(self) -> None:
        dup = [
            {"timestamp": "2024-01-01T00:00:00", "load": 1.0},
            {"timestamp": "2024-01-01T00:00:00", "load": 2.0},
            {"timestamp": "2024-01-01T02:00:00", "load": 3.0},
            {"timestamp": "2024-01-01T03:00:00", "load": 4.0},
            {"timestamp": "2024-01-01T04:00:00", "load": 5.0},
        ]
        with self.assertRaises(ValueError):
            chronological_split(dup)

    def test_missing_and_invalid_inputs_rejected(self) -> None:
        missing = [
            {"load": 1.0},
            {"timestamp": "2024-01-01T01:00:00", "load": 2.0},
            {"timestamp": "2024-01-01T02:00:00", "load": 3.0},
            {"timestamp": "2024-01-01T03:00:00", "load": 4.0},
            {"timestamp": "2024-01-01T04:00:00", "load": 5.0},
        ]
        with self.assertRaises(ValueError):
            chronological_split(missing)
        with self.assertRaises(ValueError):
            chronological_split([])
        with self.assertRaises(ValueError):
            chronological_split(build_ten_point_fixture()[:4])
        with self.assertRaises(ValueError):
            chronological_split(
                [{"timestamp": "not-a-timestamp", "load": 1.0}]
                + build_ten_point_fixture()[:4]
            )

    def test_failure_and_recovery_flow(self) -> None:
        outcome = demonstrate_failure_and_recovery()
        self.assertTrue(outcome["failure_case"]["raised"])
        self.assertEqual(outcome["failure_case"]["error_type"], "ValueError")
        self.assertEqual(
            outcome["recovery_case"]["counts"],
            {"train": 6, "validation": 2, "test": 2},
        )
        self.assertLess(
            outcome["recovery_case"]["train_last_ts"],
            outcome["recovery_case"]["validation_first_ts"],
        )
        self.assertLess(
            outcome["recovery_case"]["validation_first_ts"],
            outcome["recovery_case"]["test_first_ts"],
        )


if __name__ == "__main__":
    unittest.main()
