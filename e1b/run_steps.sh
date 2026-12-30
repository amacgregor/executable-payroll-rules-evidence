#!/usr/bin/env bash
# E1 again at the commit with the fixes (lean-payroll-ca@f62c3b5): the repository's CI steps, in CI order
# (.github/workflows/ci.yml at that commit), in a clean clone. One Lean build at a time.
# Usage: run_steps.sh <clone dir> <output dir>      (SCHEMA_PY: a python with jsonschema 4.25.1)
# Every step runs even if an earlier one fails. Each step's exit code and time go to summary.tsv.
set -u
repo=$1; out=$2
mkdir -p "$out"
cd "$repo" || exit 2
summary="$out/summary.tsv"
printf 'step\texit\tseconds\n' > "$summary"
{
  echo "commit: $(git rev-parse HEAD)"
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "toolchain file: $(cat lean-toolchain)"
  echo "lean: $(lake env lean --version 2>&1)"
  echo "python: $(python3 --version 2>&1)"
  echo "host: $(uname -srm)"
} > "$out/env.txt"
step() { local name=$1; shift; local t0=$SECONDS; "$@" > "$out/$name.log" 2>&1; local rc=$?
  printf '%s\t%s\t%s\n' "$name" "$rc" "$((SECONDS - t0))" >> "$summary"; }
clean_tree() { git add -A && git diff --cached --exit-code --stat; }
no_unfinished_ci()     { ! grep -rnwE "sorry|native_decide" --include=*.lean TaxLean Oracle.lean; }
no_unfinished_strict() { ! grep -rnE "\b(sorry|admit|native_decide)\b|^\s*axiom\s" --include=*.lean TaxLean Oracle.lean; }
by_list() { ! { grep -rnE "\[(jan|jul)20[0-9]{2}, *(jan|jul)20[0-9]{2}" --include=*.lean TaxLean Oracle.lean | grep -v "^TaxLean/Editions.lean:"; }; }
gen() { python3 scripts/gen_amounts.py && python3 scripts/gen_pdoc_tests.py && python3 scripts/gen_webras_tests.py && python3 scripts/gen_slow_periods.py && clean_tree; }
vectors() { python3 scripts/export_vectors.py && clean_tree; }
step 01-no-unfinished-ci no_unfinished_ci
step 01b-no-unfinished-strict no_unfinished_strict
step 02-proofs-use-the-list-of-editions by_list
step 03-generated-up-to-date gen
step 04-amounts-match-documents python3 scripts/check_amounts.py
step 05-every-edition-has-pdoc-results python3 scripts/check_pdoc.py
step 06-lake-build lake build TaxLean oracle
step 07-lint-defaults lake env lean scripts/lint_defaults.lean
step 08-vectors-up-to-date vectors
step 09-test-oracle python3 scripts/test_oracle.py
step 10-check-schemas "${SCHEMA_PY:-python3}" scripts/check_schemas.py
step 11-readiness python3 scripts/readiness.py --check
{ echo "final tree state:"; git status --short; } > "$out/final-tree.txt"
cat "$summary"
