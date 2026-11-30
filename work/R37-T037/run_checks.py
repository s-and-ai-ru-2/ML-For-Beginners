import json, os, platform, re, shutil, subprocess, sys, tempfile

LAB = "4-Classification/1-Introduction/applied-labs/r37-t037"
OUT = "work/R37-T037"
cmd = [sys.executable, "-m", "unittest", "discover", "-s", LAB, "-p", "test_*.py"]

real = subprocess.run(cmd, capture_output=True, text=True)
combined = real.stdout + real.stderr
m = re.search(r"Ran (\d+) tests?", combined)
n = int(m.group(1)) if m else 0

# Mutation: swap FN and FP; tests must fail (non-zero exit).
tmp = tempfile.mkdtemp()
shutil.copytree(LAB, tmp, dirs_exist_ok=True)
p = os.path.join(tmp, "example.py")
orig = open(os.path.join(LAB, "example.py")).read()
src = orig.replace('"FN": fn, "FP": fp', '"FN": fp, "FP": fn')
assert src != orig, "mutation not applied"
open(p, "w").write(src)
bad = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tmp,
                      "-p", "test_*.py"], capture_output=True, text=True)

result = {
    "python": sys.version, "platform": platform.platform(),
    "command": " ".join(cmd),
    "inputs": {"y_true": [1, 1, 0, 0], "y_pred": [1, 0, 1, 0]},
    "expected": {"TP": 1, "FN": 1, "FP": 1, "TN": 1, "precision": 0.5, "recall": 0.5},
    "tests_run": n, "real_exit_code": real.returncode,
    "mutant_exit_code": bad.returncode,
}
os.makedirs(OUT, exist_ok=True)
json.dump(result, open(f"{OUT}/results.json", "w"), indent=2)
open(f"{OUT}/unittest_real.txt", "w").write(combined)
open(f"{OUT}/unittest_mutant.txt", "w").write(bad.stdout + bad.stderr)
print(json.dumps(result, indent=2))
ok = real.returncode == 0 and n > 0 and bad.returncode != 0
print("CHECKS", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
