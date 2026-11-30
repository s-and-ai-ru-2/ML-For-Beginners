"""Unit tests for R37-T050 finite-state reward trace."""

import unittest

from example import run_episode, run_fixture_scenarios, step_chain


class TestFiniteStateRewardTrace(unittest.TestCase):
    def test_right_right_reaches_terminal_with_reward_one(self) -> None:
        result = run_episode(["right", "right"], start_state=0)
        self.assertEqual(result["final_state"], 2)
        self.assertEqual(result["total_reward"], 1)
        self.assertEqual(result["steps"], 2)
        self.assertEqual(result["terminated_reason"], "terminal_state")

    def test_repeated_left_hits_step_cap_with_reward_zero(self) -> None:
        result = run_episode(["left"] * 6, start_state=0)
        self.assertEqual(result["final_state"], 0)
        self.assertEqual(result["total_reward"], 0)
        self.assertEqual(result["steps"], 5)
        self.assertEqual(result["terminated_reason"], "step_cap")

    def test_boundary_exact_five_steps_cap_and_terminal_on_fifth_step(self) -> None:
        exact_cap = run_episode(["left"] * 5, start_state=0)
        self.assertEqual(exact_cap["steps"], 5)
        self.assertEqual(exact_cap["total_reward"], 0)
        self.assertEqual(exact_cap["terminated_reason"], "step_cap")

        reach_on_fifth = run_episode(["left", "left", "left", "right", "right"], start_state=0)
        self.assertEqual(reach_on_fifth["steps"], 5)
        self.assertEqual(reach_on_fifth["final_state"], 2)
        self.assertEqual(reach_on_fifth["total_reward"], 1)
        self.assertEqual(reach_on_fifth["terminated_reason"], "terminal_state")

    def test_boundary_terminal_and_actions_exhausted(self) -> None:
        already_terminal = step_chain(2, "left")
        self.assertEqual(already_terminal, {"next_state": 2, "reward": 0, "done": True})

        start_terminal = run_episode(["right"], start_state=2)
        self.assertEqual(start_terminal["steps"], 0)
        self.assertEqual(start_terminal["total_reward"], 0)
        self.assertEqual(start_terminal["terminated_reason"], "terminal_state")

        short_run = run_episode(["right"], start_state=0)
        self.assertEqual(short_run["final_state"], 1)
        self.assertEqual(short_run["total_reward"], 0)
        self.assertEqual(short_run["steps"], 1)
        self.assertEqual(short_run["terminated_reason"], "actions_exhausted")

    def test_fixture_runner_matches_contract(self) -> None:
        scenarios = run_fixture_scenarios()
        self.assertEqual(scenarios["reach_terminal"]["total_reward"], 1)
        self.assertEqual(scenarios["repeated_left_cap"]["total_reward"], 0)

    def test_rejects_invalid_state_and_action(self) -> None:
        with self.assertRaises(ValueError):
            step_chain(99, "right")
        with self.assertRaises(ValueError):
            step_chain(True, "right")
        with self.assertRaises(ValueError):
            step_chain(0, "jump")
        with self.assertRaises(ValueError):
            run_episode(["right"], start_state=-1)
        with self.assertRaises(ValueError):
            run_episode(["right"], start_state=0, max_steps=0)


if __name__ == "__main__":
    unittest.main()
