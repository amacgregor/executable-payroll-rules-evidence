#!/usr/bin/env bash
# E4: run the seed plan across N copies of a built clone, one worker per copy.
# Usage: run_all.sh <built clone> <scratch dir> <evidence/e4 dir> <workers>
set -u
base=$1; scratch=$2; out=$3; n=$4
here=$(cd "$(dirname "$0")" && pwd)
for i in $(seq 0 $((n - 1))); do
  if [ ! -d "$scratch/w$i" ]; then
    cp -r "$base" "$scratch/w$i"
    git -C "$scratch/w$i" checkout -q -- .
  fi
  python3 "$here/seed_amounts.py" run "$scratch/w$i" "$out/plan.json" "$out/results-w$i.jsonl" "$i" "$n" \
    > "$out/worker-$i.log" 2>&1 &
done
wait
cat "$out"/results-w*.jsonl | wc -l
