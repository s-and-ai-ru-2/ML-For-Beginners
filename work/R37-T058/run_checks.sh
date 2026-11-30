#!/usr/bin/env bash
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

python3 --version > "$SCRIPT_DIR/tool_versions.txt"

python3 4-Classification/2-Classifiers-1/applied-labs/r37-t058/example.py > "$SCRIPT_DIR/actual_output.json"
CLI_EXIT=$?
if [ "$CLI_EXIT" -ne 0 ]; then
  echo "ERROR: example.py exited with $CLI_EXIT"
  exit "$CLI_EXIT"
fi

if diff -u "$SCRIPT_DIR/expected_output.json" "$SCRIPT_DIR/actual_output.json" > "$SCRIPT_DIR/expected_vs_actual.txt"; then
  echo "MATCH: expected_output.json == actual_output.json" >> "$SCRIPT_DIR/expected_vs_actual.txt"
else
  echo "MISMATCH: expected_output.json != actual_output.json" | tee -a "$SCRIPT_DIR/expected_vs_actual.txt"
  exit 1
fi

TEST_LOG="$SCRIPT_DIR/test_output.txt"
python3 -m unittest discover -s 4-Classification/2-Classifiers-1/applied-labs/r37-t058 -p "test_*.py" -v > "$TEST_LOG" 2>&1
TEST_EXIT=$?
echo "" >> "$TEST_LOG"
echo "EXIT_CODE=$TEST_EXIT" >> "$TEST_LOG"

cat "$TEST_LOG"

if [ "$TEST_EXIT" -ne 0 ]; then
  echo "ERROR: unittest exited with $TEST_EXIT" >&2
  exit "$TEST_EXIT"
fi

if ! grep -Eq "^Ran [1-9][0-9]* tests? in " "$TEST_LOG"; then
  echo "ERROR: zero tests ran or test count missing" >&2
  exit 1
fi

if ! grep -Eq "^OK$" "$TEST_LOG"; then
  echo "ERROR: unittest did not report OK" >&2
  exit 1
fi

echo "All R37-T058 checks passed."
