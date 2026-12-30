# E2: how the edition update is replayed

Written 2026-12-29, before steps 2 to 7 were run. Step 1 had been run (`step1.log`).

The plan row says: one edition update replayed by the seven documented steps of `docs/maintaining.md`, from the documents and not from git history. Two facts shape how:

- The newest edition, 2027-01, is already in the repository, and about 40 files name it. Taking it out to add it again would test the removal, not the procedure.
- Revenu Québec's site refuses automated downloads (`docs/sources.md` says to save the PDF by hand). The agent does not work around that. Until the author saves `tp-1015.f-2027-01.pdf`, the Quebec amounts cannot be replayed.

So the replay has two parts. Together they run every step on the most real input available.

## Part A: steps 1 to 3, on the real January 2027 document

1. Fetch T4127 (124th edition) with the repository's `fetch_text.mjs`, and run `parse_sources.py`. Done: see `step1.log`.
2. Start `amounts/2027-01.json` again as a copy of `amounts/2026-07.json`. Enter every amount by reading Chapter 8 of the fetched text. The operator (the agent) does not open `printed/`, the repository's `amounts/2027-01.json`, or git history while doing it. The `quebec` block comes from TP-1015.F, so it is copied from the repository's file and marked as not replayed.
3. Run `check_amounts.py`, then `gen_amounts.py`.

Measured: every amount the operator got wrong and whether `check_amounts.py` reported it (natural errors, not seeded ones). Then, after the reported errors are fixed, any difference left between the operator's file and the repository's file. A difference that no check reported is a miss.

Limits: the operator is an AI agent, not a payroll engineer in a year-end rush. The agent had already seen a few 2027 values during E4 (for example `cpp.max2`).

## Part B: steps 4 to 7, on a new edition with no document

Add an edition `2027-07` exactly as steps 2 to 7 say (the procedure's own example name), with the amounts of 2027-01 unchanged. No July 2027 document exists, so steps 1 and 6 have no input. That is the test: an edition with no document and no calculator results should not pass.

Measured, step by step: the command, the time, what failed, every file that had to change, and whether the procedure lists it. And: does any check (`check_amounts.py`, the build, `test_oracle.py`, `readiness.py --check`, `export_vectors.py`) reject an edition that has no document behind it, and one that has no recorded calculator results?

## What counts against the claim (falsifier 2)

- A file or rule edit that the procedure does not list and that no check flags.
- An edition with no document, or no calculator results, that passes every check.
- A wrong amount from Part A that no check reports.

PDOC results are not recorded again: step 6 would send requests to CRA's live calculator. The recorded results in the repository are used.

## Part B again, at `lean-payroll-ca@f62c3b5`

Written 2026-12-30, before the rerun. The author merged the fixes asked for in `repo-fix-prompt.md` (pull requests 9 to 11; tag v5.1.3 is at 40c58ec, and #11 came after it). The agent read the new "Add an edition" and `scripts/check_pdoc.py` before writing this, and has not run any of it on a new edition.

Same test as before: add an edition `2027-07` by steps 2 to 7 as they are now written, with the amounts of 2027-01, no document and no recorded calculator results.

What is measured:

1. Step 3: does `check_amounts.py` still reject an edition with no document?
2. Step 4 now lists five files. Follow it exactly. Then, for each listed edit, leave only that one out and build: the procedure says "The build fails if one of these leaves the edition out". An edit that can be left out with every check passing is a listed step that nothing enforces. (One build at a time.)
3. Step 6: with no PDOC results, does `check_pdoc.py` fail and name the edition? This is the gap the first run found.
4. Step 7, then every CI step of `.github/workflows/ci.yml` at this commit, on the clone with the new edition.
5. The stand-in from the first run again: a hand-written `printed/t4127-2027-07.json` with no amounts. The fixes say a printed file must carry the checksum that `docs/sources.md` gives for its document. Does the stand-in still pass `check_amounts.py`? Then with a line for it added to `docs/sources.md`, which is what someone forging the file would do: that case is expected to pass, and the paper says so (CI trusts `printed/`).
6. Any file that had to change and that the procedure does not list.

What counts against the claim, as before: an unlisted edit that no check flags; an edition with no document, or no calculator results, that passes every check.

Not done: step 1 and step 6 themselves (no July 2027 document exists; recording PDOC results would send requests to CRA's live calculator).
