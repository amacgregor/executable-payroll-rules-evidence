"""E4b: rerun the `rest` check for a rule-switch seed whose build the kernel killed (GR11, "Lean exited with
code 137"). One build at a time, a killed build is retried. Added after the run, not in the frozen plan.

    python3 rules_rerun_killed.py <scratch clone> <plan-rules.json> <out.jsonl> <seed id>...
"""
import json, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from seed_amounts import drop, put

repo, plan_file, out = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
plan = {s["id"]: s for s in json.load(open(plan_file))}
LEAN_ERROR = re.compile(r"error: \S+\.lean:\d+:\d+")


def sh(*cmd):
    r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


for sid in sys.argv[4:]:
    seed = plan[sid]
    f = repo / f"amounts/{seed['edition']}.json"
    original = f.read_text()
    data = json.loads(original)
    for e in sorted(seed["edits"], key=lambda e: e["path"], reverse=True):
        drop(data, e["path"]) if e["to"] is None else put(data, e["path"], e["to"])
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    row = {"id": sid, "edition": seed["edition"], "edits": seed["edits"], "gen_exit": sh("python3", "scripts/gen_amounts.py")[0], "kills": 0}
    while True:
        code, text = sh("lake", "build", "TaxLean")
        if code == 0 or LEAN_ERROR.search(text) or "code 137" not in text or row["kills"] == 3:
            break
        row["kills"] += 1
        time.sleep(20)
    lines = [l for l in text.splitlines() if LEAN_ERROR.search(l)]
    row.update(build_exit=code, error_lines=[l[:300] for l in lines][:12], killed=code != 0 and not lines,
               error_files=sorted({re.search(r"error: (\S+\.lean):", l).group(1) for l in lines}))
    f.write_text(original)
    sh("git", "checkout", "--", "TaxLean/Editions")
    with out.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
