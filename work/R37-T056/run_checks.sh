#!/bin/sh
# Run from repo root. Saves versions, inputs, expected vs actual, and test output.
set -u
OUT=work/R37-T056
mkdir -p "$OUT"
python3 --version > "$OUT/tool_versions.txt" 2>&1
python3 -c "import unittest,sys;print('unittest',sys.version.split()[0])" >> "$OUT/tool_versions.txt"
echo 'y_true=[1,1,0,0] y_pred=[1,0,1,0]' > "$OUT/inputs.txt"
echo "{'tp': 1, 'fn': 1, 'fp': 1, 'tn': 1, 'precision': 0.5, 'recall': 0.5}" > "$OUT/expected.txt"
python3 4-Classification/4-Applied/applied-labs/r37-t056/example.py > "$OUT/actual.txt"
diff "$OUT/expected.txt" "$OUT/actual.txt" > "$OUT/diff.txt" && echo "fixture match" >> "$OUT/diff.txt"
python3 -m unittest discover -s 4-Classification/4-Applied/applied-labs/r37-t056 -p "test_*.py" -v > "$OUT/test_output.txt" 2>&1
STATUS=$?
echo "exit=$STATUS" >> "$OUT/test_output.txt"
grep -E "^Ran [1-9][0-9]* tests?" "$OUT/test_output.txt" || { echo "zero tests ran"; exit 1; }
exit $STATUS
