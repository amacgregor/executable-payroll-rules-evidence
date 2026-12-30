"""E4c follow-up, added after the formula run (not in the frozen plan). It repairs three faults of that run:

1. For a seed that passed the build, mutate_rules.py regenerated the vectors WITHOUT rebuilding the oracle
   (`lake build TaxLean` does not build it), so its "vector_lines_changed: 0" was measured on the unchanged
   oracle and means nothing. Here the oracle is rebuilt first, and added and removed lines are both counted.
2. For 11 seeds the build failed but the error pattern matched no file. Here the build log is kept.
3. Those 11 were builds that the kernel killed: the terminal this session runs in has a 16 GiB memory limit,
   and three or more workers building at once went over it ("Lean exited with code 137"). A killed build is
   not a result. This script runs ONE build at a time, retries a killed build, and never records a kill as a
   rejection.

    python3 formulas_followup.py <scratch clone> <plan-formulas.json> <e4 dir>

Seeds, from <e4 dir>/formulas-w*.jsonl: those that passed the build (their pass stands, so only the oracle is
rebuilt), and those that failed with no module named (the whole library is built again).
A seed that already has a valid row in formulas-followup-w*.jsonl is skipped; a row is valid if its build
passed or it names a Lean error. Appends to <e4 dir>/formulas-followup-w0.jsonl and keeps
<e4 dir>/formulas-followup/<id>.{log,diff}.
"""
import glob, json, pathlib, re, subprocess, sys, time

repo, plan_file, e4 = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
plan = {s["id"]: s for s in json.loads(plan_file.read_text())["seeds"]}
first = {r["id"]: r for f in glob.glob(str(e4 / "formulas-w*.jsonl")) for r in map(json.loads, open(f))}
passed = {i for i, r in first.items() if r["build_exit"] == 0}
unknown = {i for i, r in first.items() if r["build_exit"] != 0 and not r["failed_modules"]}
rows = [json.loads(l) for f in glob.glob(str(e4 / "formulas-followup-w*.jsonl")) for l in open(f)]
valid = {r["id"] for r in rows if not r.get("killed") and (r["build_exit"] == 0 or r.get("error_lines"))}
out = e4 / "formulas-followup-w0.jsonl"
keep = e4 / "formulas-followup"
keep.mkdir(exist_ok=True)
LEAN_ERROR = re.compile(r"error: \S+\.lean:\d+:\d+")


def sh(*cmd):
    r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def build(target):
    """Returns exit code, output, and how many attempts the kernel killed. Killed and no Lean error: try again."""
    kills = 0
    while True:
        code, text = sh("lake", "build", target)
        if code == 0 or LEAN_ERROR.search(text) or "code 137" not in text or kills == 3:
            return code, text, kills
        kills += 1
        time.sleep(20)


for sid in sorted((passed | unknown) - valid):
    seed = plan[sid]
    path = repo / seed["file"]
    original = path.read_text()
    a = seed["at"]
    assert original[a:a + len(seed["old"])] == seed["old"], sid
    path.write_text(original[:a] + seed["new"] + original[a + len(seed["old"]):])
    t0 = time.time()
    row = {"id": sid, "op": seed["op"], "file": seed["file"], "definition": seed["definition"], "line": seed["line"],
           "old": seed["old"], "new": seed["new"]}
    if sid in passed:
        row["build_exit"], row["build"] = 0, "not rebuilt: the first run's build passed"
        code = 0
    else:
        code, text, row["kills"] = build("TaxLean")
        row["build_exit"], row["build"] = code, "rebuilt"
        if code != 0:
            lines = [l for l in text.splitlines() if "error" in l.lower() or l.startswith("✖")]
            (keep / f"{sid}.log").write_text("\n".join(lines[:400]) + "\n")
            row["failed_targets"] = sorted(set(re.findall(r"✖ \[\d+/\d+\] (?:Building|Running) (\S+)", text)))
            row["error_lines"] = [l[:300] for l in lines if LEAN_ERROR.search(l)][:12]
            row["error_files"] = sorted({m.group(1) for l in lines for m in [re.search(r"error: (\S+\.lean):\d+", l)] if m})
            row["killed"] = not row["error_lines"]
    if code == 0:
        row["oracle_exit"], _, row["oracle_kills"] = build("oracle")
        row["export_exit"], t = sh("python3", "scripts/export_vectors.py")
        row["export_last"] = t.strip().splitlines()[-1][:300] if t.strip() else ""
        stat = sh("git", "diff", "--numstat", "--", "vectors")[1].splitlines()
        row["numstat"] = stat
        row["vector_lines_added"] = sum(int(x.split()[0]) for x in stat if x.split()[0].isdigit())
        row["vector_lines_removed"] = sum(int(x.split()[1]) for x in stat if x.split()[1].isdigit())
        (keep / f"{sid}.diff").write_text(sh("git", "diff", "--", "vectors")[1])
        row["test_oracle_exit"], t = sh("python3", "scripts/test_oracle.py")
        row["test_oracle_last"] = t.strip().splitlines()[-1][:300] if t.strip() else ""
        sh("git", "checkout", "--", "vectors")
    row["seconds"] = round(time.time() - t0, 1)
    path.write_text(original)
    with out.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
build("oracle")
