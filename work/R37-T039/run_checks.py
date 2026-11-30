import json, os, platform, re, shutil, subprocess, sys, tempfile

LAB = "6-NLP/1-Introduction-to-NLP/applied-labs/r37-t039"
OUT = "work/R37-T039"
cmd = [sys.executable, "-m", "unittest", "discover", "-s", LAB, "-p", "test_*.py"]

real = subprocess.run(cmd, capture_output=True, text=True)
combined = real.stdout + real.stderr
m = re.search(r"Ran (\d+) tests?", combined)
n = int(m.group(1)) if m else 0

# Mutation: keep one token too many; tests must fail (non-zero exit).
tmp = tempfile.mkdtemp()
shutil.copytree(LAB, tmp, dirs_exist_ok=True)
orig = open(os.path.join(LAB, "example.py")).read()
target = "retained = tokens[:budget]"
assert orig.count(target) == 1, "mutation target not found exactly once"
open(os.path.join(tmp, "example.py"), "w").write(
    orig.replace(target, "retained = tokens[:budget + 1]"))
bad = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tmp,
                      "-p", "test_*.py"], capture_output=True, text=True)

sys.path.insert(0, LAB)
import example
expected = [
    "tokenizer: whitespace split (teaching approximation, not a real model tokenizer)",
    "basic: budget=3 total=4 retained=['one', 'two', 'three'] removed=1 truncated=True",
    "empty: budget=3 total=0 retained=[] removed=0 truncated=False",
    "zero_budget: budget=0 total=2 retained=[] removed=2 truncated=True",
    "negative_budget: ERROR budget must be a non-negative integer, got -1",
    "recovered: budget=3 total=4 retained=['one', 'two', 'three'] removed=1 truncated=True",
    "compare budget=2: retained=2 removed=6 retention_ratio=0.250",
    "compare budget=4: retained=4 removed=4 retention_ratio=0.500",
    "compare budget=8: retained=8 removed=0 retention_ratio=1.000",
]
actual = example.output_lines()
comparison = example.compare(example.COMPARE_TEXT, example.COMPARE_BUDGETS)

result = {
    "python": sys.version, "platform": platform.platform(),
    "command": " ".join(cmd),
    "inputs": {
        "cases": [{"name": n_, "text": t, "budget": b}
                  for n_, t, b in example.CASES],
        "compare_text": example.COMPARE_TEXT,
        "compare_budgets": list(example.COMPARE_BUDGETS),
    },
    "expected": expected, "actual": actual,
    "actual_equals_expected": actual == expected,
    "comparison": comparison,
    "recovered_equals_basic": actual[5].split(": ", 1)[1] == actual[1].split(": ", 1)[1],
    "tests_run": n, "real_exit_code": real.returncode,
    "mutant_exit_code": bad.returncode,
}
os.makedirs(OUT, exist_ok=True)
json.dump(result, open(f"{OUT}/results.json", "w"), indent=2)
open(f"{OUT}/unittest_real.txt", "w").write(combined)
open(f"{OUT}/unittest_mutant.txt", "w").write(bad.stdout + bad.stderr)
print(json.dumps({k: v for k, v in result.items() if k != "inputs"}, indent=2))
ok = (real.returncode == 0 and n > 0 and bad.returncode != 0
      and actual == expected and result["recovered_equals_basic"])
print("CHECKS", "PASSED" if ok else "FAILED")
sys.exit(0 if ok else 1)
