"""Unit, scenario-assessment, and regression tests for 3-state chain trace."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import unittest

import example


class TestFiniteStateRewardTrace(unittest.TestCase):
    """Verify normal, boundary, failure, and applied-question checks."""

    def test_right_right_reaches_terminal_with_reward_one(self) -> None:
        result = example.run_episode(["right", "right"], start_state=0)
        self.assertEqual(result.final_state, 2)
        self.assertEqual(result.total_reward, 1)
        self.assertEqual(result.steps, 2)
        self.assertEqual(result.terminated_reason, "terminal_reached")

    def test_repeated_left_hits_step_cap_with_zero_reward(self) -> None:
        result = example.run_episode(["left"] * 6, start_state=0)
        self.assertEqual(result.final_state, 0)
        self.assertEqual(result.total_reward, 0)
        self.assertEqual(result.steps, 5)
        self.assertEqual(result.terminated_reason, "step_cap")

    def test_applied_question_1_predict_detour_output(self) -> None:
        result = example.run_episode(
            ["right", "left", "right", "right"], start_state=0
        )
        self.assertEqual(result.final_state, 2)
        self.assertEqual(result.total_reward, 1)
        self.assertEqual(result.steps, 4)
        self.assertEqual(result.terminated_reason, "terminal_reached")

    def test_applied_question_2_diagnose_terminal_entry_and_invalid_action(self) -> None:
        # Starting at terminal state 2 must not award entry reward or step further.
        already_terminal = example.run_episode(["right"], start_state=2)
        self.assertEqual(already_terminal.final_state, 2)
        self.assertEqual(already_terminal.total_reward, 0)
        self.assertEqual(already_terminal.steps, 0)
        self.assertEqual(already_terminal.terminated_reason, "already_terminal")

        # Invalid action must fail explicitly with ValueError.
        with self.assertRaises(ValueError):
            example.run_episode(["jump"], start_state=0)

    def test_applied_question_3_boundary_policy_clamps_at_zero(self) -> None:
        next_state, reward = example.step_chain(0, "left")
        self.assertEqual(next_state, 0)
        self.assertEqual(reward, 0)

    def test_invalid_state_and_max_steps_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            example.run_episode(["right"], start_state=3)
        with self.assertRaises(ValueError):
            example.run_episode(["right"], start_state=0, max_steps=0)
        with self.assertRaises(ValueError):
            example.run_episode(["right"], start_state=True)  # type: ignore[arg-type]

    def test_cli_outputs_expected_json(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["goal_run"]["final_state"], 2)
        self.assertEqual(payload["goal_run"]["total_reward"], 1)
        self.assertEqual(payload["repeated_left_run"]["steps"], 5)
        self.assertEqual(payload["repeated_left_run"]["total_reward"], 0)


if __name__ == "__main__":
    unittest.main()
