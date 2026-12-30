#!/usr/bin/env bash
# E5: baseline, then every seed of plan.json, in <workers> copies of the library.
# Usage: run_rust.sh <payroll-ca-rs clone> <built lean-payroll-ca clone> <scratch dir> <evidence/e5 dir> <workers>
set -u
lib=$1; spec=$2; scratch=$3; out=$4; workers=$5
here=$(cd "$(dirname "$0")" && pwd)
export PAYROLL_SPEC_VECTORS_DIR=$spec/vectors PAYROLL_ORACLE=$spec/.lake/build/bin/oracle PAYROLL_DIFF_SEED=1

# The unchanged library must pass everything, or no seeded failure means anything.
(cd "$lib" && cargo test --no-fail-fast) > "$out/baseline.log" 2>&1
base=$?
echo "baseline exit $base at $(date -u +%FT%TZ); oracle comparison on, PAYROLL_DIFF_SEED=1, 20,000 requests (the default)" >> "$out/run-info.txt"
[ "$base" -ne 0 ] && { echo "baseline failed: stopping" >> "$out/run-info.txt"; exit 1; }

for i in $(seq 0 $((workers - 1))); do
  rm -rf "$scratch/r$i"; cp -r "$lib" "$scratch/r$i"
  python3 "$here/seed_rust.py" run "$scratch/r$i" "$out/plan.json" "$out/results-r$i.jsonl" "$i" "$workers" > "$out/worker-$i.log" 2>&1 &
done
wait
echo "finished $(date -u +%FT%TZ): $(cat "$out"/results-r*.jsonl | wc -l) results" >> "$out/run-info.txt"
