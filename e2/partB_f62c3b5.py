"""E2 part B again, at lean-payroll-ca@f62c3b5: add an edition 2027-07 by steps 2 to 7 of docs/maintaining.md as
they are written at that commit, with no document and no recorded calculator results. Design: design.md,
"Part B again", written before this ran.

    python3 partB_f62c3b5.py <built clone at f62c3b5> <evidence/e2> <evidence/e1b/run_steps.sh> <python with jsonschema>

Everything is appended to partB-f62c3b5.log; the outcome of each measured point goes to partB-f62c3b5.json.
One Lean build at a time.
"""
import json, pathlib, re, subprocess, sys, time

repo, out, ci_runner, schema_py = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4]
log = (out / "partB-f62c3b5.log").open("a")
points = {}


def say(text=""):
    log.write(text + "\n")
    log.flush()


def sh(cmd, keep=12):
    """Run a shell command in the clone; log it, its exit code, its time and the lines that matter."""
    t0 = time.time()
    r = subprocess.run(cmd, shell=True, cwd=repo, capture_output=True, text=True, executable="/bin/bash")
    text = (r.stdout + r.stderr).strip()
    lines = text.splitlines()
    errors = [l for l in lines if re.search(r"error|✖|isn't|no PDOC|mismatch|differs|Traceback|doesn't|must|another copy|no amounts|gives no checksum", l)]
    shown = errors[:keep] if r.returncode else lines[-keep:]
    say(f"$ {cmd}\n" + "\n".join("  " + l[:300] for l in shown) + f"\nexit {r.returncode}   ({time.time() - t0:.0f} s)\n")
    return r.returncode, text


def edit(path, old, new, count=1):
    p = repo / path
    s = p.read_text()
    assert s.count(old) == count, (path, old, s.count(old))
    p.write_text(s.replace(old, new))


# The edits of step 4, one entry for each thing the step names.
def e0_verified():
    src = (repo / "TaxLean/Editions/Jan2027/Verified.lean").read_text()
    (repo / "TaxLean/Editions/Jul2027/Verified.lean").write_text(src.replace("Jan2027", "Jul2027").replace("jan2027", "jul2027"))

def ea_import_amounts():
    edit("TaxLean/Editions.lean", "import TaxLean.Editions.Jan2027.Amounts\n", "import TaxLean.Editions.Jan2027.Amounts\nimport TaxLean.Editions.Jul2027.Amounts\n")

def eb_editions():
    edit("TaxLean/Editions.lean", "jul2026, jan2027]", "jul2026, jan2027, jul2027]")

def ec_taxlean_import():
    edit("TaxLean.lean", "import TaxLean.Editions.Jan2027.Verified\n", "import TaxLean.Editions.Jan2027.Verified\nimport TaxLean.Editions.Jul2027.Verified\n")

def ed_quebec_table():
    line = "theorem table_jan2027 : TableVerified jan2027.quebec.brackets := by verify_table jan2027\n"
    edit("TaxLean/Editions/QuebecTax.lean", line, line + line.replace("jan2027", "jul2027"))

def ee_quebec_verified():
    s = (repo / "TaxLean/Editions/Quebec.lean").read_text()
    a, b = s.index("theorem verified_jan2027"), s.index("end TaxLean.Quebec")
    block = s[a:b]
    (repo / "TaxLean/Editions/Quebec.lean").write_text(s[:b] + block.replace("jan2027", "jul2027") + s[b:])

def ef_employer_verified():
    line = "theorem verified_jan2027 : Verified jan2027 := by verify_employer jan2027\n"
    edit("TaxLean/Editions/Employer.lean", line, line + line.replace("jan2027", "jul2027"))

def eg_claims():
    edit("TaxLean/Claims.lean", "import TaxLean.Editions.Jan2027.Verified\n", "import TaxLean.Editions.Jan2027.Verified\nimport TaxLean.Editions.Jul2027.Verified\n")
    edit("TaxLean/Claims.lean", "rcases he with rfl | rfl | rfl | rfl | rfl | rfl\n", "rcases he with rfl | rfl | rfl | rfl | rfl | rfl | rfl\n")
    line = "  · exact ⟨Jan2027.verified, QuebecTax.table_jan2027, Quebec.verified_jan2027, Employer.verified_jan2027⟩\n"
    edit("TaxLean/Claims.lean", line, line + line.replace("Jan2027", "Jul2027").replace("jan2027", "jul2027"))

STEP4 = [("copy Verified.lean and change the names", e0_verified),
         ("TaxLean/Editions.lean: import its Amounts", ea_import_amounts),
         ("TaxLean/Editions.lean: add it to `editions`", eb_editions),
         ("TaxLean.lean: import its Verified", ec_taxlean_import),
         ("TaxLean/Editions/QuebecTax.lean: add table_<name>", ed_quebec_table),
         ("TaxLean/Editions/Quebec.lean: add verified_<name>", ee_quebec_verified),
         ("TaxLean/Editions/Employer.lean: add verified_<name>", ef_employer_verified),
         ("TaxLean/Claims.lean: import its Verified, and add a case to editions_verified", eg_claims)]
STEP4_FILES = ["TaxLean.lean", "TaxLean/Editions.lean", "TaxLean/Editions/QuebecTax.lean", "TaxLean/Editions/Quebec.lean",
               "TaxLean/Editions/Employer.lean", "TaxLean/Claims.lean"]

say(f"E2 part B again: add an edition 2027-07 by steps 2 to 7 of docs/maintaining.md, in a clone of lean-payroll-ca@"
    f"{subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=repo, capture_output=True, text=True).stdout.strip()}. "
    f"Started {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}.\nNo July 2027 document exists, so step 1 has no input.\n")
assert subprocess.run(["git", "status", "--short"], cwd=repo, capture_output=True, text=True).stdout == "", "clone is not clean"

say("### Step 2: copy the newest edition, set name and effective")
d = json.loads((repo / "amounts/2027-01.json").read_text())
d["name"], d["effective"] = "jul2027", "2027-07-01"
(repo / "amounts/2027-07.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
say("amounts/2027-07.json written: the amounts of 2027-01, name jul2027, effective 2027-07-01\n")

say("### Step 3: the amounts check with no document for the new edition, then generate the Lean amounts")
rc, _ = sh("python3 scripts/check_amounts.py")
points["step 3: check_amounts.py rejects an edition with no document"] = rc != 0
sh("python3 scripts/gen_amounts.py")
rc, _ = sh("python3 scripts/check_pdoc.py")
points["after step 3: check_pdoc.py rejects the edition"] = rc != 0

say("### Step 4: every edit the step lists, and nothing else")
for name, fn in STEP4:
    fn()
    say(f"  done: {name}")
sh("git status --short")

say("### Step 5: lake build")
rc, _ = sh("lake build TaxLean oracle")
points["step 5: the build passes after step 4 as written"] = rc == 0

say("### Step 6: no PDOC results exist for 2027-07. Generate the PDOC tests anyway, then the new check")
sh("python3 scripts/gen_pdoc_tests.py")
rc, text = sh("python3 scripts/check_pdoc.py")
points["step 6: check_pdoc.py rejects an edition with no calculator results"] = rc != 0
points["step 6: its message names the edition"] = "2027-07" in text

say("### Step 7: raise the second number of specVersion, build the oracle, export the vectors")
edit("Oracle.lean", 'def specVersion : String := "5.1.3"', 'def specVersion : String := "5.2.0"')
sh("lake build oracle")
sh("python3 scripts/export_vectors.py")
say("### Step 7, second part: the counts in docs/readiness.json (the procedure now lists this)")
rc, text = sh("python3 scripts/readiness.py --check")
points["step 7: readiness.py --check fails until the counts follow"] = rc != 0
for _ in range(3):
    fixes = re.findall(r"domains\[(\d+)\]\.items\[(\d+)\]\.counts\[(\d+)\] mismatch in \S+: expected (\d+), got (\d+)", text)
    if not fixes:
        break
    r = json.loads((repo / "docs/readiness.json").read_text())
    for dom, item, count, _, got in fixes:
        r["domains"][int(dom)]["items"][int(item)]["counts"][int(count)]["equals"] = int(got)
    (repo / "docs/readiness.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n")
    say(f"  {len(fixes)} counts in docs/readiness.json set to what vectors/summary.json has")
    rc, text = sh("python3 scripts/readiness.py --check")
points["step 7: readiness.py --check passes once the listed counts are edited"] = rc == 0
say("Files changed or added by steps 2 to 7:")
sh("git status --short", keep=60)

say("## The repository's CI steps on the clone with the edition 2027-07 (no document, no calculator results)")
say("The changes are committed in the scratch clone first, as a pull request would have them; CI's two \"up to date\" steps compare with the commit.")
sh("git add -A && git commit -q -m 'E2 part B: edition 2027-07 with no document and no calculator results (scratch only)' && git log --oneline | head -1")
ci_out = out / "partB-f62c3b5-ci"
subprocess.run(f"SCHEMA_PY={schema_py} bash {ci_runner} {repo} {ci_out}", shell=True, capture_output=True, text=True, executable="/bin/bash")
summary = (ci_out / "summary.tsv").read_text()
say(summary)
ci = {l.split("\t")[0]: l.split("\t")[1] for l in summary.splitlines()[1:]}
points["CI steps that reject the edition"] = sorted(k for k, v in ci.items() if v != "0")
points["CI steps that pass"] = sorted(k for k, v in ci.items() if v == "0")
rc, text = sh('echo \'{"edition":"2027-07","province":"ON","P":26,"I":200000}\' | .lake/build/bin/oracle | cut -c1-160')
points["the oracle answers requests for 2027-07"] = '"error"' not in text

say("## The stand-in document of the first run: printed/t4127-2027-07.json written by hand with no amounts. Not a real document.")
(repo / "printed/t4127-2027-07.json").write_text(json.dumps({"document": "t4127-2027-07.txt", "sha256": "0" * 64, "amounts": {}}, indent=1) + "\n")
rc, _ = sh("python3 scripts/check_amounts.py")
points["stand-in with no amounts and no checksum in docs/sources.md: check_amounts.py rejects it"] = rc != 0

say("## A forged document: the same file with one amount copied from the January file, and a checksum line added to docs/sources.md for it. Not a real document.")
jan = json.loads((repo / "printed/t4127-2027-01.json").read_text())
first = next(iter(jan["amounts"].items()))
(repo / "printed/t4127-2027-07.json").write_text(json.dumps({"document": "t4127-2027-07.txt", "sha256": "0" * 64, "amounts": {first[0]: first[1]}}, indent=1) + "\n")
edit("docs/sources.md", "  t4127-2027.txt\n", "  t4127-2027.txt\n" + "0" * 64 + "  t4127-2027-07.txt\n")
rc, _ = sh("python3 scripts/check_amounts.py")
points["forged printed file with a matching line in docs/sources.md: check_amounts.py rejects it"] = rc != 0
rc, _ = sh("python3 scripts/check_pdoc.py")
points["with the forged document: check_pdoc.py still rejects the edition"] = rc != 0
sh("git checkout -q -- docs/sources.md && rm printed/t4127-2027-07.json && git status --short")

say("## Step 4, one listed edit left out at a time: does the build fail? (from the committed state with every edit made)")
enforced = {}
# The two edits to TaxLean/Editions.lean go last: after them every module that imports it is built again.
for name, fn in STEP4[:1] + STEP4[3:] + STEP4[1:3]:
    for f in STEP4_FILES:
        subprocess.run(["git", "checkout", "-q", "HEAD~1", "--", f], cwd=repo)
    (repo / "TaxLean/Editions/Jul2027/Verified.lean").unlink(missing_ok=True)
    for other, g in STEP4:
        if other != name:
            g()
    say(f"### left out: {name}")
    rc, _ = sh("lake build TaxLean oracle", keep=6)
    enforced[name] = rc != 0
    rc2, _ = sh("python3 scripts/check_pdoc.py", keep=4)
    subprocess.run(["git", "checkout", "-q", "HEAD", "--", "."], cwd=repo)
points["step 4 edits whose absence fails the build"] = enforced

say(f"Finished {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}.")
(out / "partB-f62c3b5.json").write_text(json.dumps(points, indent=1, ensure_ascii=False) + "\n")
print(json.dumps(points, indent=1, ensure_ascii=False))
