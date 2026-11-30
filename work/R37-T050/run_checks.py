"""Reproducible verification script for R37-T050."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB_DIR = ROOT / "8-Reinforcement/1-QLearning/applied-labs/r37-t050"
WORK_DIR = Path(__file__).resolve().parent


def main() -> int:
    py_ver = subprocess.run([sys.executable, "--version"], capture_output=True, text=True, check=True)
    git_ver = subprocess.run(["git", "--version"], capture_output=True, text=True, check=True)
    tool_versions = (py_ver.stdout or py_ver.stderr).strip() + "\n" + git_ver.stdout.strip() + "\n"
    (WORK_DIR / "tool_versions.txt").write_text(tool_versions, encoding="utf-8")

    example_proc = subprocess.run(
        [sys.executable, str(LAB_DIR / "example.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if example_proc.returncode != 0:
        raise AssertionError(f"example.py exited with {example_proc.returncode}: {example_proc.stderr}")

    inputs_data = json.loads((WORK_DIR / "inputs.json").read_text(encoding="utf-8"))
    actual_data = json.loads(example_proc.stdout)
    expected_data = json.loads((WORK_DIR / "expected_output.json").read_text(encoding="utf-8"))
    (WORK_DIR / "actual_output.json").write_text(
        json.dumps(actual_data, indent=2) + "\n", encoding="utf-8"
    )

    sys.path.insert(0, str(LAB_DIR))
    import example as lab_example

    recomputed = {
        key: lab_example.run_episode(
            spec["actions"],
            start_state=spec["start_state"],
            max_steps=spec["max_steps"],
        )
        for key, spec in inputs_data.items()
    }
    if recomputed != expected_data or actual_data != expected_data:
        raise AssertionError(f"Mismatch: expected={expected_data}, actual={actual_data}")

    (WORK_DIR / "expected_vs_actual.txt").write_text(
        "PASS: actual_output.json matches expected_output.json for reach_terminal and repeated_left_cap.\n"
        f"example.py exit_code={example_proc.returncode}\n",
        encoding="utf-8",
    )

    test_proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(LAB_DIR), "-p", "test_*.py", "-v"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    combined_test_out = (test_proc.stdout + test_proc.stderr).strip()
    (WORK_DIR / "unittest_output.txt").write_text(
        combined_test_out + f"\nexit_code={test_proc.returncode}\n", encoding="utf-8"
    )
    if test_proc.returncode != 0:
        raise AssertionError(f"unittest exited with {test_proc.returncode}\n{combined_test_out}")
    match = re.search(r"Ran (\d+) test", combined_test_out)
    if not match or int(match.group(1)) <= 0:
        raise AssertionError(f"Expected nonzero test count, got: {combined_test_out}")

    mutant_code = (
        "import sys, unittest; "
        f"sys.path.insert(0, {str(LAB_DIR)!r}); "
        "import example; "
        "example.run_episode = lambda actions, start_state=0, max_steps=5: "
        "{'start_state': start_state, 'final_state': -1, 'total_reward': 99, 'steps': 0, 'terminated_reason': 'broken', 'trace': []}; "
        "suite = unittest.defaultTestLoader.discover(start_dir="
        f"{str(LAB_DIR)!r}, pattern='test_*.py'); "
        "res = unittest.TextTestRunner(verbosity=2).run(suite); "
        "sys.exit(0 if res.wasSuccessful() else 1)"
    )
    neg_proc = subprocess.run(
        [sys.executable, "-c", mutant_code],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    neg_out = (neg_proc.stdout + neg_proc.stderr).strip()
    (WORK_DIR / "negative_check.txt").write_text(
        neg_out + f"\nexit_code={neg_proc.returncode}\n", encoding="utf-8"
    )
    if neg_proc.returncode == 0:
        raise AssertionError("Negative check unexpectedly passed with exit code 0")

    print(f"R37-T050 checks PASSED (tests_run={match.group(1)}, negative_exit={neg_proc.returncode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
