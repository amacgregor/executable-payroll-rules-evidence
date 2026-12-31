# Evidence for *Executable Payroll Rules: Empirical Evaluation of a Multi-Layer Verification Pipeline for Canadian Statutory Updates*

[![DOI](https://zenodo.org/badge/github/1518423084.svg)](https://doi.org/10.5281/zenodo.25802725)

This repository has the scripts, plans and raw results behind the tables in the paper. The paper measures which checks
catch an error in [`lean-payroll-ca`](https://github.com/amacgregor/lean-payroll-ca), a Lean 4 specification of Canada's
payroll deduction formulas.

[`summary.md`](summary.md) has the full results of the runs with seeded errors.

## Where each result is

| Folder | Experiment | Tables in the paper |
|---|---|---|
| [`e1/`](e1) | [Clean builds of the repositories](#clean-builds) | Section VII-D |
| [`e1b/`](e1b) | [Clean build after the fixes](#clean-builds) | I, and the build facts in Section III-C |
| [`e2/`](e2) | [Replay of the January 2027 update](#replay) | V, VI |
| [`e4/`](e4) | [Wrong amounts](#wrong-amounts) | III, IV, X |
| [`e4/`](e4) | [Rule switches](#rule-switches) | III, VII, X |
| [`e4/`](e4) | [Changed formulas](#changed-formulas) | III, VIII, IX, X |
| [`e5/`](e5) | [Errors in the Rust library](#rust-library) | XI |
| [`e8/`](e8) | [Recount of the calculator results](#calculator-results) | II |

The folder names are the experiment numbers of the evaluation plan. The logs use them too: `E4a` is wrong amounts,
`E4b` is rule switches and `E4c` is changed formulas.

## Check the tables without a build

These commands read the recorded results and repeat no experiment. They need Python 3.12 and a clone of `lean-payroll-ca`
at `9b64a2f`. Run them from the root of this repository:

```bash
git clone https://github.com/amacgregor/lean-payroll-ca ../lean-payroll-ca-9b64a2f
git -C ../lean-payroll-ca-9b64a2f checkout 9b64a2f3678eefe2f8d6ace69ec4a746c06042cd
python3 -I analyze.py . | diff - summary.md
python3 -I e4/formulas_split.py ../lean-payroll-ca-9b64a2f . | diff - e4/formulas-split.md
python3 -I e2/count_replay.py ../lean-payroll-ca-9b64a2f . | diff - e2/count-replay.txt
python3 -I e8/recount.py ../lean-payroll-ca-9b64a2f | diff - e8/recount.json
```

No output from `diff` means that the recount matches the stored file. To compare the stored files with the paper:

| Table | Where its numbers are |
|---|---|
| I | No numbers. `e1b/summary.tsv` has the result of each CI step |
| II | `e8/recount.json`, as described below |
| III | The number of errors of each kind, in the `seeds` columns of `summary.md`, E4a to E4c |
| IV | `summary.md`, E4a, the second table, "With the PDOC tests regenerated". The first table is from before that rerun |
| V | `e2/count-replay.txt` |
| VI | `e2/partB-f62c3b5.json` and `e2/partB-f62c3b5-reading.md` |
| VII | `summary.md`, E4b. Add the two E rows, the two "G province" rows and the two "G calculator setting" rows |
| VIII | `e4/formulas-split.md` for the changes that the build rejects, and the first two rows of E4c for the rest |
| IX | `summary.md`, E4c, the table under "Of the 19 that pass every step" |
| X, amounts | The `all` row of the table used for Table IV |
| X, rule switches | The `all` row of E4b. The six that pass all fail vector drift, so the last column is 20 + 6 |
| X, formulas | The list under the table in `e4/formulas-split.md`. The last column is 60 less the 19 in E4c that pass every CI step |
| XI | `summary.md`, E5. Amounts are the sum of the A, B and C rows, and formulas are the sum of the F and H rows |

For Table II, "Answered" for PDOC is the 3,868 compared cases plus the 23 that are not explained. "Matches the
published formulas" is the compared cases less the cases that match only with departures on, which `recount.json` calls
named differences: 3,868 − 1,029 for PDOC and 93 − 43 for WebRAS.

## Set up a new run

You need Lean 4.37.0 through [elan](https://github.com/leanprover/elan), Python 3.12, and Cargo 1.96.1 for the Rust
library. Allow 16 GiB of memory for each Lean build, and run one build at a time. Our first run had several builds at once
on a machine with 16 GiB, and the system stopped some of them.

Run this from the root of this repository:

```bash
export EV=$PWD WORK=$PWD/../evidence-work
mkdir -p $WORK/out/e1 $WORK/out/e1b $WORK/out/e2 $WORK/out/e4 $WORK/out/e5
cd $WORK
git clone https://github.com/amacgregor/lean-payroll-ca reference
git -C reference checkout 9b64a2f3678eefe2f8d6ace69ec4a746c06042cd
git clone https://github.com/amacgregor/lean-payroll-ca fixed
git -C fixed checkout f62c3b5b9c01aef3c3681799b7d354786d2f768f
git clone https://github.com/amacgregor/lean-employment-ca employment
git -C employment checkout 708e210f214a8fd3bf0451e7462aefc4a6b1abbb
git clone https://github.com/amacgregor/payroll-ca-rs rust
git -C rust checkout 826775250419a161425243154db444d36902b6bd
python3 -m venv venv && venv/bin/pip install jsonschema==4.25.1
export SCHEMA_PY=$WORK/venv/bin/python
(cd reference && lake build TaxLean oracle)
cp -r reference scratch
cp $EV/e4/plan*.json out/e4/ && cp $EV/e5/plan.json out/e5/
```

| Clone | Commit | Used for |
|---|---|---|
| `reference` | `9b64a2f` | The unchanged specification that results are compared with |
| `scratch` | `9b64a2f` | The copy that the scripts put errors into |
| `fixed` | `f62c3b5` | The specification after the fixes that the replay led to |
| `employment` | `708e210` | The employment standards repository |
| `rust` | `8267752` | The Rust library that follows the specification |

The commands below write to `$WORK/out`. Keep new results out of this repository's folders, because most scripts skip an
error that already has a result in the output file.

## Clean builds

`run_steps.sh` runs the repository's own CI steps in order and records each exit code and time.

```bash
bash $EV/e1/run_steps.sh payroll $WORK/reference $WORK/out/e1
bash $EV/e1/run_steps.sh employment $WORK/employment $WORK/out/e1
bash $EV/e1b/run_steps.sh $WORK/fixed $WORK/out/e1b
```

To list the axioms that the proofs use, run this after the clean build:

```bash
cd $WORK/fixed && lake env lean $EV/e1/axioms_payroll.lean
```

Results: `*summary.tsv`, one log per step, `*env.txt` with the versions, and `*axioms.log`.

## Replay

An AI agent entered the January 2027 edition again from the agencies' documents, then added a made-up July 2027 edition
that has no document and no calculator results. [`e2/design.md`](e2/design.md) has the method, written before the run.

The two entry scripts hold the amounts as the agent typed them:

```bash
git clone $WORK/reference $WORK/replay
python3 $EV/e2/enter_2027_01.py $WORK/replay
python3 $EV/e2/enter_quebec_2027_01.py $WORK/replay
```

The second script writes a source note that `check_amounts.py` in `lean-payroll-ca` can't read, so the document comparison
stops with a `TypeError`. The agent made this mistake during the replay, and `e2/partA-quebec.log` records it. Correct the
note, then compare the entry with the documents and with the stored file:

```bash
sed -i.bak 's/TP-1015.F (2027-01), replayed entry/TP-1015.F-V (2027-01)/' $WORK/replay/amounts/2027-01.json
(cd $WORK/replay && python3 scripts/check_amounts.py)
diff $WORK/replay/amounts/2027-01.json $EV/e2/partA-entered-2027-01.json
```

The July 2027 edition at `f62c3b5`, in a copy of the clone that the clean build made:

```bash
cp -r $WORK/fixed $WORK/fixed-2027-07
python3 -I $EV/e2/partB_f62c3b5.py $WORK/fixed-2027-07 $WORK/out/e2 $EV/e1b/run_steps.sh $SCHEMA_PY
```

| File in `e2/` | Contents |
|---|---|
| `count-replay.txt` | The number of amounts typed (270) and the number that differ (0) |
| `partA-entered-2027-01.json` | The January 2027 file as the agent entered it, with the source note corrected |
| `step1.log`, `partA.log`, `partA-quebec.log` | The January 2027 entry, with the checksums of the documents |
| `partB.log` | The July 2027 edition at `9b64a2f` |
| `partB-f62c3b5.log`, `.json`, `-ci/` | The July 2027 edition at `f62c3b5` |
| [`partB-f62c3b5-reading.md`](e2/partB-f62c3b5-reading.md) | What the second run shows |
| `partB-*-edition-2027-07.patch` | The files added for the July 2027 edition |
| [`repo-fix-prompt.md`](e2/repo-fix-prompt.md) | The instructions for the fixes between the two commits |

`partA.log` counts 302 values because it compares the whole file, including the Quebec amounts before they were typed.

## Wrong amounts

`plan.json` has 239 wrong amounts for the January 2027 edition. The script puts them in one at a time and runs each check
by itself.

```bash
cd $WORK
python3 $EV/e4/seed_amounts.py run scratch out/e4/plan.json out/e4/results-w0.jsonl 0 1
```

Two later runs complete the results. The first regenerates the PDOC tests for each error, as the update procedure does.
The second repeats the document comparison at `f62c3b5`.

```bash
python3 -I $EV/e4/amounts_pdoc_regenerated.py scratch out/e4 out/e4/amounts-pdoc-regenerated.jsonl
python3 $EV/e4/amounts_recheck.py fixed out/e4/plan.json $EV/e4 out/e4/amounts-recheck-f62c3b5.jsonl
```

The second script needs no Lean build. Its third argument is the folder with the `results-w*.jsonl` files of the first run,
here the stored ones. It prints how many errors are rejected and how many have the same result as in that run, 239 for both.
If the folder has no results, the second count is 0, which doesn't mean that the results differ.

Results: `results-w*.jsonl`, `amounts-pdoc-regenerated.jsonl` and `amounts-recheck-f62c3b5.jsonl`.

## Rule switches

`plan-rules.json` has 26 changes to the settings that say which rule applies. `survivors_detail.py` takes the changes that
passed every check and lists the stored test cases that they alter.

```bash
cd $WORK
python3 $EV/e4/seed_rules.py run scratch out/e4/plan-rules.json out/e4/rules-w0.jsonl 0 1
python3 -I $EV/e4/survivors_detail.py scratch reference out/e4/plan-rules.json out/e4/survivors-detail ER00 ER01 ER02 GR10 GR11 GR13
```

Results: `rules-w*.jsonl`, `rules-rerun-killed.jsonl` and `survivors-detail/`. `rules-rerun-killed.jsonl` replaces the
result of `GR11`, whose first build ran out of memory. `survivors-detail/` replaces `rules-survivors.jsonl`, which counted
only added lines.

## Changed formulas

`plan-formulas.json` has 60 changes to the formulas, 10 of each kind. The first script builds the library with each change.
The second rebuilds the oracle for the changes that pass and regenerates the stored test cases.

```bash
cd $WORK
python3 $EV/e4/mutate_rules.py run scratch out/e4/plan-formulas.json out/e4/formulas-w0.jsonl 0 1
python3 -I $EV/e4/formulas_followup.py scratch out/e4/plan-formulas.json out/e4
```

For the changes that pass every CI step, two more scripts look for a request that gets a different answer. The first uses
generated requests. The second uses requests written for ten of the formulas.

```bash
SEEDS="FM09 HM11 HM12 HM13 HM14 HM16 HM17 HM18 HM19 HM21 HM25 HM26 HM27 HM42 HM45 HM48 HM51 HM52 HM53"
python3 -I $EV/e4/formulas_differential.py scratch reference out/e4/plan-formulas.json out/e4/formulas-differential $SEEDS
python3 -I $EV/e4/settle_undetermined.py scratch reference out/e4/plan-formulas.json out/e4/formulas-settle
```

Add `--targeted` or `--modes` before `$SEEDS` for the other two sets of generated requests. We left `HM45` and `HM52` out
of those sets, because the first set already showed a difference.

| File in `e4/` | Contents |
|---|---|
| `formulas-w*.jsonl` | The build result of each change |
| `formulas-followup-w*.jsonl`, `formulas-followup/` | The effect on the stored test cases, and the repeated builds |
| `formulas-differential/` | The comparison on generated requests |
| [`formulas-settle/settle-undetermined.md`](e4/formulas-settle/settle-undetermined.md) | What each of the ten changes does |
| [`formulas-split.md`](e4/formulas-split.md) | Which kind of check rejected each change |

Use `formulas-followup-w*.jsonl` for the effect on the stored test cases. The counts in `formulas-w*.jsonl` came from an
oracle that had not been rebuilt. A failed build with no `error_lines` ran out of memory and is not a result.

## Rust library

`plan.json` has 239 errors of the same kinds for `payroll-ca-rs`. The script tests the unchanged library first and stops if
a test fails.

```bash
bash $EV/e5/run_rust.sh $WORK/rust $WORK/reference $WORK $WORK/out/e5 1
```

Results: `baseline.log` and `results-r*.jsonl`. The `timing-*` files are trial runs that we used to estimate the time.

## Calculator results

`recount.py` counts the recorded results of the two official calculators again from the raw files in `lean-payroll-ca`.

```bash
python3 -I $EV/e8/recount.py $WORK/reference | diff - $EV/e8/recount.json
```

## How the runs were made

- An AI coding agent wrote the scripts and ran them under the author's direction on 29 and 30 December 2026.
- Each plan of errors was written before its run. `e4/run-info.txt` and `e5/run-info.txt` have the SHA-256 checksums.
- We wrote the follow-up scripts after the first results, so they are not part of the plans.
- Our runs used several copies of the clone at once, through `run_all.sh`, `run_next.sh` and `run_rust.sh`. That is why the
  results are split into files such as `results-w0.jsonl` to `results-w5.jsonl`.
- In `e2/partA-quebec.log` and `e2/partB.log`, `<work>/` replaces the path of a temporary folder. We changed no other
  output.
- Some files mention "the brief", the author's planning notes for the paper. They are not included.

## What is not included

T4127 belongs to the Canada Revenue Agency and TP-1015.F to Revenu Québec, so neither is copied here.
[`docs/sources.md`](https://github.com/amacgregor/lean-payroll-ca/blob/main/docs/sources.md) in `lean-payroll-ca` has their
addresses and checksums. The papers that the paper cites are not included either.

## License

The code and data are under the [MIT license](LICENSE). To cite them, see
[`CITATION.cff`](CITATION.cff). The paper uses release 1.0.0, [10.5281/zenodo.25802726](https://doi.org/10.5281/zenodo.25802726).
