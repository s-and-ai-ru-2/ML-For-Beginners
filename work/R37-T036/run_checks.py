import json, os, platform, re, shutil, subprocess, sys, tempfile

LAB = "1-Introduction/4-techniques-of-ML/applied-labs/r37-t036"
OUT = "work/R37-T036"
cmd = [sys.executable, "-m", "unittest", "discover", "-s", LAB, "-p", "test_*.py"]

real = subprocess.run(cmd, capture_output=True, text=True)
combined = real.stdout + real.stderr
m = re.search(r"Ran (\d+) tests?", combined)
n = int(m.group(1)) if m else 0

# Mutation: make every control count as "related"; tests must fail.
tmp = tempfile.mkdtemp()
shutil.copytree(LAB, tmp, dirs_exist_ok=True)
orig = open(os.path.join(LAB, "example.py")).read()
target = "return bool(_keywords(threat) & _keywords(control))"
mutated = orig.replace(target, "return True")
assert mutated != orig, "mutation not applied"
open(os.path.join(tmp, "example.py"), "w").write(mutated)
bad = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tmp,
                      "-p", "test_*.py"], capture_output=True, text=True)

sys.path.insert(0, LAB)
import example, baseline
actual = {k: example.check_scenario(v) for k, v in example.FIXTURES.items()}
before = {k: baseline.check_scenario(v) for k, v in example.FIXTURES.items()}
expected = {
    "complete": {"status": "pass", "errors": [], "flags": []},
    "missing_asset": {"status": "fail", "errors": ["missing:asset"], "flags": []},
    "unrelated_control": {"status": "review", "errors": [],
                          "flags": ["control_unrelated_to_threat"]},
}

result = {
    "python": sys.version, "platform": platform.platform(),
    "command": " ".join(cmd),
    "inputs": example.FIXTURES,
    "expected": expected, "actual": actual,
    "before_refactor": before,
    "before_equals_after": before == actual,
    "actual_equals_expected": actual == expected,
    "tests_run": n, "real_exit_code": real.returncode,
    "mutant_exit_code": bad.returncode,
}
os.makedirs(OUT, exist_ok=True)
json.dump(result, open(f"{OUT}/results.json", "w"), indent=2)
open(f"{OUT}/unittest_real.txt", "w").write(combined)
open(f"{OUT}/unittest_mutant.txt", "w").write(bad.stdout + bad.stderr)
print(json.dumps({k: v for k, v in result.items() if k != "inputs"}, indent=2))
ok = (real.returncode == 0 and n > 0 and bad.returncode != 0
      and actual == expected and before == actual)
print("CHECKS", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
