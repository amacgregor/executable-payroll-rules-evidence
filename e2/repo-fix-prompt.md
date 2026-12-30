# Prompt for a session in `lean-payroll-ca`

Written 2026-12-29 from the findings of E2 (`partB.log`, `partA-quebec.log`, `step1.log`). The author runs it; the agent of this folder does not change that repository.

```text
Work in this repository (lean-payroll-ca, branch from main at 9b64a2f). A replay of "Add an edition" in
docs/maintaining.md found one step that no check enforces, two edits the procedure does not list, and some
smaller faults. Fix them as below. Do not change anything under TaxLean/Rules/, amounts/, pdoc/ or webras/,
nothing in printed/ but the checksum line of item 6, and no stored result in vectors/: the fixes are to
checks, scripts, CI and docs only.
If a fix seems to need a change to one of those, stop and tell me.

1. Enforce step 6: every edition must have recorded calculator results.
   Today an edition with no PDOC results passes every check. Reproduce it first: copy amounts/2027-01.json to
   amounts/2027-07.json with name "jul2027" and effective "2027-07-01", follow steps 3 to 7, and give it a
   printed/t4127-2027-07.json with an empty "amounts" object. check_amounts.py, lake build, test_oracle.py,
   check_schemas.py and readiness.py --check all pass, and the oracle answers requests for 2027-07.
   Add a check, run in CI, that fails with a message naming the edition when an edition in `editions`
   (amounts/<yyyy-mm>.json) has no compared PDOC cases. Decide the minimum with me before you code it; my
   starting point is: at least one compared case for every province and territory that PDOC serves, per
   edition. If an edition is exempt on purpose, the exemption is a named entry with a reason, in one place,
   the way LEFT_OUT works in check_amounts.py. Say in the docs what the check does not cover (Quebec income
   tax is checked against WebRAS, by hand-entered cases, for 2026 and 2027 only).
   Then show that the reproduction above now fails, and remove the reproduction.

2. Make step 4 of "Add an edition" complete.
   It does not say to import the new Amounts file in TaxLean/Editions.lean; the build fails with
   "Unknown identifier `jul2027`". Add that to the step. Also say, where it belongs in the procedure, that
   the case counts in docs/readiness.json must follow vectors/summary.json (readiness.py --check fails on
   them after step 7: t4127-only.jsonl and quebec-rules.jsonl gained cases for the new edition).
   Read the whole procedure once more against a real run and list any other file a new edition touches.

3. check_amounts.py: the Quebec guide is chosen by the note in quebec.tax.source.
   a. If the note has no "TP-1015.F-V (<edition>)", the script dies with
      "TypeError: 'NoneType' object is not subscriptable". Give a message that names the field and the form
      it must have.
   b. A note that names last year's guide is caught today only because the two guides print some of the
      same amounts. Check it directly: the guide named must be the one for the edition's year, unless a
      named exception says otherwise.

4. parse_sources.py: given the French guide (TP-1015.F, not TP-1015.F-V) it stops in brackets() with
   "ValueError: max() iterable argument is empty". Detect the wrong document and say so. Do the same
   wherever a table is not found: name the document and the table.

5. printed/ is trusted by CI, because the documents are not in the repository. A hand-written printed/ file
   passes check_amounts.py. At least make check_amounts.py fail when a printed file's "sha256" is not the
   checksum that docs/sources.md gives for that document, and say in docs/maintaining.md that only someone
   holding the documents can rebuild printed/.

6. T4127, 124th edition: the page fetched on 2026-12-29 with scripts/fetch_text.mjs has sha256
   9cc36aa708a10af03a611601e7b91f1b83231e6646c0910f7ddee87adb87459d, not the
   bbf0eb9b...78f450 in docs/sources.md. parse_sources.py reads the same 108 amounts in 138 places from it.
   Fetch it again, confirm, and update the checksum in docs/sources.md and printed/t4127-2027-01.json. If
   you can tell what CRA changed, note it in docs/sources.md.

7. Counts that are out of date in the docs. vectors/summary.json and vectors/quebec-webras.jsonl have 93
   WebRAS cases, 43 of them differing (so 50 the same as the published formulas). These are out of date:
   README.md line 111 ("| WebRAS | 89 | 47 | 89 |"), docs/disagreements.md line 15 ("42 of 89"),
   docs/maintaining.md line 169 ("89"). Correct them, and look for other counts that have drifted. If a
   check can keep them in step (readiness.py already compares counts), prefer that to editing by hand.

8. README.md says of the libraries in other languages "None of those is written yet". payroll-ca-rs and
   payroll-ca-ex are public. Correct the sentence.

For each item: make the change, run the check that proves it, and show me the output. Run the full CI
steps at the end (.github/workflows/ci.yml, in order) and show that all pass. Confirm with
`git diff 9b64a2f --stat -- TaxLean/Rules amounts pdoc webras printed vectors` what changed there: nothing
should but the checksum line of item 6. One commit per item. Do not push and do not
tag a release; I will review first.
```

After the author merges it, this folder reruns E2 part B at the new commit, and checks that `TaxLean/`, `amounts/` and `vectors/` are unchanged so that E1, E4, E5, E7 and E8 still stand.
