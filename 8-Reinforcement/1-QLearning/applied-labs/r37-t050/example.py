"""R37-T050: Three-state chain finite-state reward trace.

Illustrates state transitions, terminal handling, and bounded episodes for
``8-Reinforcement/1-QLearning/README.md`` using Python 3 standard library only.
"""

from __future__ import annotations

import json
from typing import Dict, List, Sequence

VALID_STATES = (0, 1, 2)
TERMINAL_STATE = 2
MAX_STEPS = 5
VALID_ACTIONS = ("left", "right")


def step_chain(state: int, action: str) -> Dict[str, object]:
    """Execute one deterministic transition in the three-state chain.

    Lesson mapping:
    - ``state`` (s) -> ``next_state`` (s') via ``action`` (a)
    - ``reward`` (r) is 1 only on entry into terminal state 2, else 0.
    """
    if isinstance(state, bool) or state not in VALID_STATES:
        raise ValueError(f"invalid state {state!r}; expected one of {VALID_STATES}")
    if action not in VALID_ACTIONS:
        raise ValueError(f"invalid action {action!r}; expected one of {VALID_ACTIONS}")
    if state == TERMINAL_STATE:
        return {"next_state": TERMINAL_STATE, "reward": 0, "done": True}

    delta = -1 if action == "left" else 1
    next_state = max(0, min(TERMINAL_STATE, state + delta))
    done = next_state == TERMINAL_STATE
    reward = 1 if done else 0
    return {"next_state": next_state, "reward": reward, "done": done}


def run_episode(
    actions: Sequence[str],
    start_state: int = 0,
    max_steps: int = MAX_STEPS,
) -> Dict[str, object]:
    """Simulate a bounded episode on the three-state chain.

    Public inputs -> lesson concepts:
    - ``start_state``: initial agent state ``s_0``
    - ``actions``: policy action sequence ``[a_0, a_1, ...]``
    - ``max_steps``: episode horizon cap (default 5)

    Public outputs -> lesson concepts:
    - ``final_state``: terminal or cap-time state ``s_T``
    - ``total_reward``: undiscounted cumulative return ``sum(r_t)``
    - ``steps``: number of executed transitions ``T <= max_steps``
    - ``terminated_reason``: ``'terminal_state'``, ``'step_cap'``, or ``'actions_exhausted'``
    - ``trace``: step-by-step ``(s, a, s', r, done)`` trajectory
    """
    if isinstance(start_state, bool) or start_state not in VALID_STATES:
        raise ValueError(f"invalid start_state {start_state!r}")
    if isinstance(max_steps, bool) or max_steps <= 0:
        raise ValueError(f"max_steps must be positive, got {max_steps}")

    state = start_state
    total_reward = 0
    trace: List[Dict[str, object]] = []
    terminated_reason = "actions_exhausted"

    if state == TERMINAL_STATE:
        return {
            "start_state": start_state,
            "final_state": state,
            "total_reward": 0,
            "steps": 0,
            "terminated_reason": "terminal_state",
            "trace": trace,
        }

    for action in actions:
        if len(trace) >= max_steps:
            terminated_reason = "step_cap"
            break
        outcome = step_chain(state, action)
        next_state = int(outcome["next_state"])
        reward = int(outcome["reward"])
        done = bool(outcome["done"])
        total_reward += reward
        trace.append(
            {
                "step": len(trace) + 1,
                "state": state,
                "action": action,
                "next_state": next_state,
                "reward": reward,
                "done": done,
            }
        )
        state = next_state
        if done:
            terminated_reason = "terminal_state"
            break
    else:
        if len(trace) >= max_steps:
            terminated_reason = "step_cap"

    return {
        "start_state": start_state,
        "final_state": state,
        "total_reward": total_reward,
        "steps": len(trace),
        "terminated_reason": terminated_reason,
        "trace": trace,
    }


def run_fixture_scenarios() -> Dict[str, Dict[str, object]]:
    """Run the two reference trajectories from state 0."""
    return {
        "reach_terminal": run_episode(["right", "right"], start_state=0),
        "repeated_left_cap": run_episode(["left"] * 6, start_state=0),
    }


if __name__ == "__main__":
    print(json.dumps(run_fixture_scenarios(), indent=2))
