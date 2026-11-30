# Applied Lab R37-T050: Finite-State Reward Trace

## Connection to Lesson
This local example extends [Introduction to Reinforcement Learning and Q-Learning](../../README.md) by isolating **state transitions**, **terminal handling**, and **bounded episodes** (analogous to capping `walk()` path length in the lesson's Challenge).

### Mapping Inputs & Outputs to Lesson Concepts
- `start_state` -> initial agent state $s_0 \in \{0, 1, 2\}$
- `actions` -> policy action sequence $a_t \in \{\text{left}, \text{right}\}$
- `step_chain(s, a)` -> deterministic environment transition $(s, a) \to (s', r, \text{done})$ where $r = 1$ only on entry into terminal state `2`
- `max_steps` (`5`) -> bounded episode horizon preventing infinite loops
- `final_state`, `total_reward`, `steps`, `terminated_reason`, `trace` -> episode outcome, cumulative return, horizon count, termination cause (`terminal_state`, `step_cap`, or `actions_exhausted`), and transition history

## Prerequisite Tools & Scope Limitations
- **Prerequisite tools:** Python 3 standard library only (`json`, `unittest`) and a local checkout; no `numpy`, `rlboard.py`, external datasets, or Q-table training loop is required.
- **Simulated inputs:** Simulates a **deterministic 3-state chain** with fixed action sequences rather than stochastic exploration or 2D grid navigation.
- **Simplifications stop here:** Does **not** learn a Q-table, optimize hyperparameters, or make claims about real hardware, cloud services, or trained-model performance.

## Exact Invocation & Expected Output

```bash
python3 8-Reinforcement/1-QLearning/applied-labs/r37-t050/example.py
```

Expected output summary:
- `["right", "right"]` from `start_state=0` (`max_steps=5`): `final_state=2`, `total_reward=1`, `steps=2`, `terminated_reason="terminal_state"`
- `["left"] * 6` from `start_state=0` (`max_steps=5`): `final_state=0`, `total_reward=0`, `steps=5`, `terminated_reason="step_cap"`

Run unit tests:

```bash
python3 -m unittest discover -s 8-Reinforcement/1-QLearning/applied-labs/r37-t050 -p "test_*.py"
```
