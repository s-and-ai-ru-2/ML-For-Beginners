"""Finite-state reward trace simulation for a 3-state chain (teaching example).

Simulates a deterministic 3-state chain (states 0, 1, 2) with actions
"left" and "right", terminal state 2, reward 1 only on entry into state 2,
and a 5-step episode cap. Uses only the Python 3 standard library.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import Sequence

TERMINAL_STATE = 2
MAX_EPISODE_STEPS = 5
VALID_STATES = (0, 1, 2)
VALID_ACTIONS = ("left", "right")


@dataclass(frozen=True)
class StepTrace:
    """Single step record in an episode trace."""

    step: int
    state: int
    action: str
    next_state: int
    reward: int


@dataclass(frozen=True)
class EpisodeResult:
    """Summary of a simulated finite-state episode."""

    note: str
    start_state: int
    max_steps: int
    final_state: int
    total_reward: int
    steps: int
    terminated_reason: str
    trace: list[StepTrace]


def step_chain(state: int, action: str) -> tuple[int, int]:
    """Advance one step in the 3-state chain and return (next_state, reward)."""
    if isinstance(state, bool) or state not in VALID_STATES:
        raise ValueError(f"invalid state {state!r}: must be one of {VALID_STATES}")
    if action not in VALID_ACTIONS:
        raise ValueError(f"invalid action {action!r}: must be one of {VALID_ACTIONS}")

    if state == TERMINAL_STATE:
        return TERMINAL_STATE, 0

    if action == "left":
        next_state = max(0, state - 1)
    else:
        next_state = min(TERMINAL_STATE, state + 1)

    reward = 1 if next_state == TERMINAL_STATE else 0
    return next_state, reward


def run_episode(
    actions: Sequence[str],
    start_state: int = 0,
    max_steps: int = MAX_EPISODE_STEPS,
) -> EpisodeResult:
    """Run an episode up to max_steps or until terminal state 2 is entered."""
    if isinstance(start_state, bool) or start_state not in VALID_STATES:
        raise ValueError(
            f"invalid start_state {start_state!r}: must be one of {VALID_STATES}"
        )
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
        raise ValueError("max_steps must be a positive integer")

    state = start_state
    total_reward = 0
    trace: list[StepTrace] = []

    if state == TERMINAL_STATE:
        return EpisodeResult(
            note="deterministic 3-state chain simulation (no Q-table training)",
            start_state=start_state,
            max_steps=max_steps,
            final_state=state,
            total_reward=0,
            steps=0,
            terminated_reason="already_terminal",
            trace=trace,
        )

    for action in actions:
        if len(trace) >= max_steps:
            return EpisodeResult(
                note="deterministic 3-state chain simulation (no Q-table training)",
                start_state=start_state,
                max_steps=max_steps,
                final_state=state,
                total_reward=total_reward,
                steps=len(trace),
                terminated_reason="step_cap",
                trace=trace,
            )

        next_state, reward = step_chain(state, action)
        total_reward += reward
        trace.append(
            StepTrace(
                step=len(trace) + 1,
                state=state,
                action=action,
                next_state=next_state,
                reward=reward,
            )
        )
        state = next_state

        if state == TERMINAL_STATE:
            return EpisodeResult(
                note="deterministic 3-state chain simulation (no Q-table training)",
                start_state=start_state,
                max_steps=max_steps,
                final_state=state,
                total_reward=total_reward,
                steps=len(trace),
                terminated_reason="terminal_reached",
                trace=trace,
            )

    terminated_reason = (
        "step_cap" if len(trace) >= max_steps else "actions_exhausted"
    )
    return EpisodeResult(
        note="deterministic 3-state chain simulation (no Q-table training)",
        start_state=start_state,
        max_steps=max_steps,
        final_state=state,
        total_reward=total_reward,
        steps=len(trace),
        terminated_reason=terminated_reason,
        trace=trace,
    )


def main() -> int:
    """Run the two canonical fixtures and print deterministic JSON."""
    goal_run = run_episode(["right", "right"], start_state=0)
    left_cap_run = run_episode(["left"] * 6, start_state=0)
    report = {
        "note": "local 3-state chain simulation; no Q-learning training or external environment",
        "goal_run": asdict(goal_run),
        "repeated_left_run": asdict(left_cap_run),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
