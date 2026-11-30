# Finite-State Reward Trace: Scenario Assessment (`R37-T059`)

This lab extends [Introduction to Reinforcement Learning and Q-Learning](../../README.md) with a deterministic 3-state chain simulation implemented using only the Python 3 standard library.

> **Important limitation:** This is a fixed-action, deterministic 3-state chain simulation (`states = {0, 1, 2}`) with no Q-table updates, exploration/exploitation policy, or external environment.

## Environment Rules

- **States**: `0`, `1`, `2` (`2` is terminal).
- **Actions**: `"left"` (`max(0, state - 1)`) and `"right"` (`min(2, state + 1)`).
- **Reward**: `1` only on entry into terminal state `2`; `0` otherwise.
- **Episode Cap**: `5` steps maximum (`max_steps = 5`).

## Canonical Fixtures

1. **Goal run** (`start_state=0`, `actions=["right", "right"]`):
   - `final_state=2`, `total_reward=1`, `steps=2`, `terminated_reason="terminal_reached"`.
2. **Repeated-left cap** (`start_state=0`, `actions=["left"] * 6`):
   - `final_state=0`, `total_reward=0`, `steps=5`, `terminated_reason="step_cap"`.

## Applied Scenario Questions (with Rationales and Executable Checks)

1. **Predict an output**: Starting at state `0` with `actions=["right", "left", "right", "right"]` and `max_steps=5`, what are `final_state`, `total_reward`, and `steps`?
   - **Answer**: `final_state=2`, `total_reward=1`, `steps=4`, `terminated_reason="terminal_reached"`.
   - **Rationale**: The chain visits `0 -> 1 -> 0 -> 1 -> 2`; entering state `2` on step 4 awards `1` and ends the episode before the 5-step cap.
   - **Executable check**: `test_applied_question_1_predict_detour_output` in `test_example.py`.

2. **Diagnose a failure**: What happens if an episode starts already at terminal state `2` (`start_state=2`), or if an unsupported action `"jump"` is passed?
   - **Answer**: Starting at `2` terminates immediately with `steps=0`, `total_reward=0`, `terminated_reason="already_terminal"` (no duplicate entry reward); `"jump"` raises `ValueError`.
   - **Rationale**: Reward `1` is granted *only on entry* into state `2`, and invalid actions must fail fast rather than silently defaulting.
   - **Executable check**: `test_applied_question_2_diagnose_terminal_entry_and_invalid_action` in `test_example.py`.

3. **Choose a boundary policy**: At state `0`, should `"left"` wrap around to `2`, raise an error, or clamp at `0`?
   - **Answer**: Clamp at `0` (`max(0, state - 1)`).
   - **Rationale**: Wrapping `0 -> 2` would falsely grant reward `1` for moving away from the goal; clamping models a wall at `0` so repeated `"left"` hits the 5-step cap with `total_reward=0`.
   - **Executable check**: `test_applied_question_3_boundary_policy_clamps_at_zero` in `test_example.py`.

## How to Run

From the repository root:

```bash
python3 8-Reinforcement/1-QLearning/applied-labs/r37-t059/example.py
python3 -m unittest discover -s 8-Reinforcement/1-QLearning/applied-labs/r37-t059 -p "test_*.py"
```
