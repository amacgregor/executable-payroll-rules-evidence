# E2 part B at `lean-payroll-ca@f62c3b5`: what the run shows

2026-12-30. Run by `partB_f62c3b5.py`; log `partB-f62c3b5.log`, measured points `partB-f62c3b5.json`, CI step logs in `partB-f62c3b5-ci/`. Design: `design.md`, "Part B again", written before the run.

| Question | At `9b64a2f` (first run) | At `f62c3b5` |
|---|---|---|
| An edition with no document | rejected by `check_amounts.py` | rejected by `check_amounts.py` |
| An edition with no recorded calculator results | **passed every check** | **rejected** by the new `check_pdoc.py` ("no PDOC results in pdoc/2027-07/ that the build compares"), which is a CI step |
| Step 4 followed exactly as written | build failed: the import in `TaxLean/Editions.lean` was not listed | build passes first time (31 s) |
| Each listed edit of step 4 left out, one at a time | not measured | the build fails for 7 of 8. The eighth is the import in `TaxLean.lean`, which the procedure names as the exception (`TaxLean/Claims.lean` imports the same file) |
| Counts in `docs/readiness.json` | not listed; flagged by `readiness.py --check` | listed in step 7; flagged the same way; passes after the two counts are edited |
| Hand-written `printed/` file with no amounts | passed `check_amounts.py` | rejected: no checksum for it in `docs/sources.md`, and no amounts |
| Forged `printed/` file (one amount, and a checksum line added to `docs/sources.md`) | not measured | passes `check_amounts.py`, as that script's own notes say it would; `check_pdoc.py` still rejects the edition |

## One edit the procedure still does not list

CI's step "Generated Lean files are up to date" fails on the finished edition. `scripts/gen_webras_tests.py` rewrites `TaxLean/Editions/QuebecWebras.lean`: 18 examples of WebRAS cases whose pay date is in the new edition move from `jan2027.asWebras` to `jul2027.asWebras`. "Add an edition" says the exporter moves those cases in `vectors/` (step 7) and does not say to run this generator. A check flags it, so it does not count against the claim; it is one more line for the procedure.

CI's step "Vectors are up to date" also failed in this run, only because the step before it had left that file staged. The exported vectors did not differ.

## Against falsifier 2

- An edit the procedure does not list and no check flags: none found. One unlisted edit, flagged by CI (above).
- An edition with no document, or with no calculator results, that passes every check: no. Both are rejected, each by its own check.

## Limits

- Steps 1 and 6 were not done: no July 2027 document exists, and recording PDOC results would send requests to CRA's live calculator.
- The amounts of the new edition were those of 2027-01, so nothing about a changed amount or rule was tested here (that is E4).
- CI trusts `printed/` and `docs/sources.md`. Someone who writes both by hand passes the document comparison. The run shows it; the repository's docs now say it.
- One operator, who also wrote the prompt for the fixes.
