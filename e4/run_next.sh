#!/usr/bin/env bash
# E4: after the amounts plan finishes, run the rule-switch plan and then the formula plan.
# Usage: run_next.sh <scratch dir> <evidence/e4 dir>
set -u
scratch=$1; out=$2
here=$(cd "$(dirname "$0")" && pwd)

while pgrep -f "seed_amounts.py run" > /dev/null; do sleep 30; done
echo "amounts plan finished $(date -u +%FT%TZ): $(cat "$out"/results-w*.jsonl | wc -l) results" >> "$out/run-info.txt"

# Rule switches and settings: six workers, one module build each.
for i in 0 1 2 3 4 5; do
  git -C "$scratch/w$i" checkout -q -- .
  python3 "$here/seed_rules.py" run "$scratch/w$i" "$out/plan-rules.json" "$out/rules-w$i.jsonl" "$i" 6 > "$out/rules-worker-$i.log" 2>&1 &
done
wait
echo "rules plan finished $(date -u +%FT%TZ): $(cat "$out"/rules-w*.jsonl | wc -l) results" >> "$out/run-info.txt"

# Formulas: each mutant rebuilds the whole library, so three workers.
for i in 0 1 2; do
  git -C "$scratch/w$i" checkout -q -- .
  python3 "$here/mutate_rules.py" run "$scratch/w$i" "$out/plan-formulas.json" "$out/formulas-w$i.jsonl" "$i" 3 > "$out/formulas-worker-$i.log" 2>&1 &
done
wait
echo "formulas plan finished $(date -u +%FT%TZ): $(cat "$out"/formulas-w*.jsonl | wc -l) results" >> "$out/run-info.txt"
