# Evidence for *Executable Payroll Rules: A Formally Checked Reference for Canadian Payroll*

An AI coding agent wrote these scripts and ran them under the author's direction, on 29 and 30 December 2026. Appendix A of the paper says which files are behind each table. The code and the data in this folder are under the MIT license (`LICENSE`).

Everything a result in the paper rests on is in this folder: the script that ran, the plan it ran from, and its output. The clones the scripts run in are scratch and can be deleted; this file says how to make them again.

## Set up again

```
git clone https://github.com/amacgregor/lean-payroll-ca    && git -C lean-payroll-ca checkout 9b64a2f3678eefe2f8d6ace69ec4a746c06042cd
git clone https://github.com/amacgregor/lean-payroll-ca v513 && git -C v513 checkout f62c3b5b9c01aef3c3681799b7d354786d2f768f   # the commit with the fixes
git clone https://github.com/amacgregor/lean-employment-ca && git -C lean-employment-ca checkout 708e210f214a8fd3bf0451e7462aefc4a6b1abbb
python3 -m venv venv && venv/bin/pip install jsonschema==4.25.1
```

Lean 4.37.0 through elan (each repo's `lean-toolchain` selects it). Python 3.12. Host details are in `e1/*-env.txt`.

## What is here

| Folder | Plan rows | Run with | Outputs |
|---|---|---|---|
| `e1/` | E1, E7, E9 | `SCHEMA_PY=venv/bin/python bash e1/run_steps.sh <payroll\|employment> <clone> e1` ; axiom audit: copy `e1/axioms_<repo>.lean` into the clone and `lake env lean` it | `*-summary.tsv`, one log per CI step, `*-env.txt`, `*-final-tree.txt`, `*-axioms.log` |
| `e4/` | E4 | `python3 e4/seed_amounts.py plan <clone> e4/plan.json` then `bash e4/run_all.sh <built clone> <scratch dir> e4 6`; then `bash e4/run_next.sh <scratch dir> e4` | `plan*.json` (frozen before each run; hashes in `run-info.txt`), `results-w*.jsonl` (amounts), `rules-w*.jsonl`, `formulas-w*.jsonl`, `timing-A001-*` Follow-ups, added after the runs: `python3 -I e4/survivors_detail.py <scratch clone> <clean built clone> e4/plan-rules.json e4/survivors-detail ER00 ER01 ER02 GR10 GR13` (supersedes `e4/rules-survivors.jsonl`, which counted added lines only); `bash e4/run_followup.sh <scratch dir> e4` (one build at a time: formula seeds with the oracle rebuilt, and the seeds whose builds the kernel killed; the vector counts in `e4/formulas-w*.jsonl` are void, and rows of `e4/formulas-followup-w*.jsonl` with no `error_lines` and a failed build are killed builds). Then `python3 -I e4/formulas_differential.py <scratch clone> <clean built clone> e4/plan-formulas.json e4/formulas-differential [--targeted or --modes] <seed ids>` compares changed and unchanged oracles on generated requests. `summary.md` is written by `python3 -I analyze.py . > summary.md`. **Run one Lean build at a time: the terminal's cgroup has a 16 GiB limit, and `run_all.sh` and `run_next.sh` with several workers went over it.** |

| `e5/` | E5 | `python3 e5/seed_rust.py plan <payroll-ca-rs clone> e5/plan.json` then `bash e5/run_rust.sh <payroll-ca-rs clone> <built lean-payroll-ca clone> <scratch dir> e5 2` | `plan.json`, `baseline.log`, `results-r*.jsonl`, `run-info.txt` |
| `e2/` | E2 | `design.md` says how. Step 1: `cd scripts && npm ci && node fetch_text.mjs <url> ../spec/t4127-2027.txt`. Step 2: `python3 e2/enter_2027_01.py <clone>` | `step1.log`, `partA.log`, `partA-quebec.log`, `partB.log`; `repo-fix-prompt.md` is the prompt for the fixes to `lean-payroll-ca` |
| `e1b/` | E1 at `f62c3b5` | `SCHEMA_PY=venv/bin/python bash e1b/run_steps.sh <clone at f62c3b5> e1b`; axiom audit: in the clone, `lake env lean <path to>/e1/axioms_payroll.lean` | `summary.tsv`, one log per CI step, `env.txt`, `final-tree.txt`, `axioms.log` |
| `e2/` again | E2 part B at `f62c3b5` | `python3 -I e2/partB_f62c3b5.py <built clone at f62c3b5> e2 e1b/run_steps.sh venv/bin/python` | `partB-f62c3b5.log`, `partB-f62c3b5.json`, `partB-f62c3b5-ci/`, `partB-f62c3b5-reading.md` |
| `e4/` follow-up 3 | E4c | `python3 -I e4/settle_undetermined.py <scratch clone at 9b64a2f> <built clone at 9b64a2f> e4/plan-formulas.json e4/formulas-settle`; then in the built clone `lake env lean <path to>/e4/formulas-settle/method2.lean` | `formulas-settle/settle.jsonl`, `requests.json`, `method2.out`, `settle-undetermined.md` |
| `e4/` amounts with PDOC tests regenerated | E4a | in a clone at `9b64a2f` after `lake build TaxLean.Editions.Jan2027.Pdoc`: `python3 -I e4/amounts_pdoc_regenerated.py <that clone> e4 e4/amounts-pdoc-regenerated.jsonl`. Corrects the PDOC column of the amount runs, which skipped `gen_pdoc_tests.py` | `amounts-pdoc-regenerated.jsonl` |
| `e4/` amounts at `f62c3b5` | E4a | `python3 -I e4/amounts_recheck.py <clone at f62c3b5> e4/plan.json e4 e4/amounts-recheck-f62c3b5.jsonl` | `amounts-recheck-f62c3b5.jsonl` |
| `e2/` patches | E2 part B | made with `git diff` in the scratch clones; `vectors/` left out, with its `--stat` beside each | `partB-9b64a2f-edition-2027-07.patch` and `partB-f62c3b5-edition-2027-07.patch`: the edition added in each replay. `partA-entered-2027-01.json`: the January 2027 file as the second operator entered it (differs from the repository's only in its source note) |
| `e5/` timing | E5 | one seed run before the plan, to estimate the run's length | `timing-one-seed.plan.json`, `timing-one-seed.jsonl` |
| `e8/` | E8 | `python3 -I e8/recount.py <clone> > e8/recount.json` | `recount.json` |
| `analyze.py` | E4, E5, E6 | `python3 -I analyze.py . > summary.md` | `summary.md`: one table per run, and it says when a run has not finished |

The Rust library: `git clone https://github.com/amacgregor/payroll-ca-rs && git -C payroll-ca-rs checkout 826775250419a161425243154db444d36902b6bd`.

The fetched T4127 text is CRA's and the Quebec guide is Revenu Québec's; neither is kept here. `e2/step1.log` and `e2/partA-quebec.log` have their checksums.

## Reading notes

- Lines that name `e1`, `E4a` and so on use the plan's names for the runs. "The brief" is the author's private plan for the paper and is not included.
- `e2/partA.log` says 302 values: that compares the whole file, with the Quebec block still copied from the repository. `e2/count_replay.py` counts the amounts that were typed: 270, none different.
- `e4/formulas_split.py` was added on 30 December 2026, after the runs. It sorts the recorded errors of the rejected formulas into proofs, fixed cases and calculator results.
- In `e2/partA-quebec.log` and `e2/partB.log` the path of the scratch folder is replaced with `<work>/`. No other output was changed.
- `e4/rules-survivors.jsonl` and the vector counts in `e4/formulas-w*.jsonl` are superseded, as the table above says.

## Not included

- T4127 is CRA's text and TP-1015.F is Revenu Québec's. `lean-payroll-ca/docs/sources.md` has their addresses and checksums. To repeat step 1 of the replay, fetch them from the agencies.
- The papers cited in the related work.

## Rules

- A plan file is written and hashed before its run. It is never edited after.
- Outputs are appended by the scripts. Nothing in them is edited by hand.
- The working repositories are never touched. All runs are in clones.
