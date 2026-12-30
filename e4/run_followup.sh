#!/usr/bin/env bash
# E4c and E4b follow-ups, ONE build at a time: the terminal's memory limit (16 GiB) kills builds run three at once.
# Usage: run_followup.sh <scratch dir> <evidence/e4 dir>
set -u
scratch=$1; out=$2
here=$(cd "$(dirname "$0")" && pwd)
git -C "$scratch/w0" checkout -q -- .
python3 -I "$here/formulas_followup.py" "$scratch/w0" "$out/plan-formulas.json" "$out" > "$out/formulas-followup-worker-0.log" 2>&1
echo "formulas follow-up finished $(date -u +%FT%TZ): $(cat "$out"/formulas-followup-w*.jsonl | wc -l) rows" >> "$out/run-info.txt"
git -C "$scratch/w0" checkout -q -- .
python3 -I "$here/rules_rerun_killed.py" "$scratch/w0" "$out/plan-rules.json" "$out/rules-rerun-killed.jsonl" GR11 > "$out/rules-rerun-worker.log" 2>&1
echo "rules rerun (GR11) finished $(date -u +%FT%TZ)" >> "$out/run-info.txt"
