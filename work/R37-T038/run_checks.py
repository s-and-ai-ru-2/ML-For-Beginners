import json, os, platform, re, shutil, subprocess, sys, tempfile

LAB = "2-Regression/2-Data/applied-labs/r37-t038"
OUT = "work/R37-T038"
cmd = [sys.executable, "-m", "unittest", "discover", "-s", LAB, "-p", "test_*.py"]

real = subprocess.run(cmd, capture_output=True, text=True)
combined = real.stdout + real.stderr
m = re.search(r"Ran (\d+) tests?", combined)
n = int(m.group(1)) if m else 0

# Mutation: compute RMSE as MAE; tests must fail (non-zero exit).
tmp = tempfile.mkdtemp()
shutil.copytree(LAB, tmp, dirs_exist_ok=True)
orig = open(os.path.join(LAB, "example.py")).read()
target = "return math.sqrt(sum(d * d for d in diffs) / len(diffs))"
mutated = orig.replace(target, "return sum(abs(d) for d in diffs) / len(diffs)")
assert mutated != orig, "mutation not applied"
open(os.path.join(tmp, "example.py"), "w").write(mutated)
bad = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tmp,
                      "-p", "test_*.py"], capture_output=True, text=True)

sys.path.insert(0, LAB)
import example
expected = {
    "valid": "MAE=0.666667 RMSE=0.816497",
    "identical": "MAE=0.000000 RMSE=0.000000",
    "length_mismatch": "ERROR length mismatch: truth has 3 values, prediction has 2",
    "missing_value": "ERROR prediction[1] is missing (None)",
    "empty": "ERROR empty input: need at least one (truth, prediction) pair",
    "recovered": "MAE=0.666667 RMSE=0.816497",
}
actual = {name: example.format_result(t, p) for name, t, p in example.CASES}
inputs = {name: {"truth": t, "prediction": p} for name, t, p in example.CASES}

result = {
    "python": sys.version, "platform": platform.platform(),
    "command": " ".join(cmd),
    "inputs": inputs, "expected": expected, "actual": actual,
    "actual_equals_expected": actual == expected,
    "recovered_equals_valid": actual["recovered"] == actual["valid"],
    "tests_run": n, "real_exit_code": real.returncode,
    "mutant_exit_code": bad.returncode,
}
os.makedirs(OUT, exist_ok=True)
json.dump(result, open(f"{OUT}/results.json", "w"), indent=2)
open(f"{OUT}/unittest_real.txt", "w").write(combined)
open(f"{OUT}/unittest_mutant.txt", "w").write(bad.stdout + bad.stderr)
print(json.dumps({k: v for k, v in result.items() if k != "inputs"}, indent=2))
ok = (real.returncode == 0 and n > 0 and bad.returncode != 0
      and actual == expected and actual["recovered"] == actual["valid"])
print("CHECKS", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
