#!/usr/bin/env bash
# E1: run each repo's own CI steps, in CI order, in a clean clone at a pinned commit.
# Usage: run_steps.sh <payroll|employment> <clone dir> <output dir>
# Every step runs even if an earlier one fails. Each step's exit code and time go to summary.tsv.
set -u
which=$1; repo=$2; out=$3
mkdir -p "$out"
cd "$repo" || exit 2
summary="$out/$which-summary.tsv"
printf 'step\texit\tseconds\n' > "$summary"
{
  echo "repo: $which"
  echo "commit: $(git rev-parse HEAD)"
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "toolchain file: $(cat lean-toolchain)"
  echo "lean: $(lake env lean --version 2>&1)"
  echo "python: $(python3 --version 2>&1)"
  echo "host: $(uname -srm)"
} > "$out/$which-env.txt"

step() { # step <name> <command...>
  local name=$1; shift
  local t0=$SECONDS
  "$@" > "$out/$which-$name.log" 2>&1
  local rc=$?
  printf '%s\t%s\t%s\n' "$name" "$rc" "$((SECONDS - t0))" >> "$summary"
}

clean_tree() { git add -A && git diff --cached --exit-code --stat; }

if [ "$which" = payroll ]; then
  src="TaxLean Oracle.lean"; targets="TaxLean oracle"
else
  src="Employment Oracle.lean"; targets="Employment oracle"
fi

# CI's own check, then a stricter one (also admit and axiom declarations).
no_unfinished_ci()     { ! grep -rnwE "sorry|native_decide" --include=*.lean $src; }
no_unfinished_strict() { ! grep -rnE "\b(sorry|admit|native_decide)\b|^\s*axiom\s" --include=*.lean $src; }
step 01-no-unfinished-ci no_unfinished_ci
step 02-no-unfinished-strict no_unfinished_strict

if [ "$which" = payroll ]; then
  gen() { python3 scripts/gen_amounts.py && python3 scripts/gen_pdoc_tests.py && python3 scripts/gen_webras_tests.py && python3 scripts/gen_slow_periods.py && clean_tree; }
  step 03-generated-up-to-date gen
  step 04-amounts-match-documents python3 scripts/check_amounts.py
fi

step 05-lake-build lake build $targets

if [ "$which" = employment ]; then
  step 06-lint-defaults lake env lean scripts/lint_defaults.lean
fi

vectors() { python3 scripts/export_vectors.py && clean_tree; }
step 07-vectors-up-to-date vectors
step 08-test-oracle python3 scripts/test_oracle.py
if [ -n "${SCHEMA_PY:-}" ]; then
  step 09-check-schemas "$SCHEMA_PY" scripts/check_schemas.py
fi
step 10-readiness python3 scripts/readiness.py --check

echo "final tree state:" > "$out/$which-final-tree.txt"
git status --short >> "$out/$which-final-tree.txt"
cat "$summary"
