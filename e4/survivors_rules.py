"""E4b follow-up, added after the rule-switch run: for each seed that every check passed, does the change
alter any stored result? Rebuilds the oracle with the change and regenerates the vectors.

    python3 survivors_rules.py <built clone> <plan-rules.json> <rules results glob dir> <out.jsonl>

Not a check. It separates a change that the checks do not see from one that changes nothing the vectors exercise.
"""
import glob, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from seed_amounts import drop, put

repo, plan_file, res_dir, out = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], pathlib.Path(sys.argv[4])
plan = {s["id"]: s for s in json.load(open(plan_file))}
results = [json.loads(l) for f in glob.glob(res_dir + "/rules-w*.jsonl") for l in open(f)]
survivors = sorted(r["id"] for r in results if not any(c["rejects"] for c in r["checks"].values()))


def sh(*cmd):
    r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1][:200] if (r.stdout + r.stderr).strip() else ""


for sid in survivors:
    seed = plan[sid]
    f = repo / f"amounts/{seed['edition']}.json"
    original = f.read_text()
    data = json.loads(original)
    for e in sorted(seed["edits"], key=lambda e: e["path"], reverse=True):
        drop(data, e["path"]) if e["to"] is None else put(data, e["path"], e["to"])
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    row = {"id": sid, "edition": seed["edition"], "edits": seed["edits"]}
    row["gen"] = sh("python3", "scripts/gen_amounts.py")
    row["oracle"] = sh("lake", "build", "oracle")
    row["export"] = sh("python3", "scripts/export_vectors.py")
    d = subprocess.run(["git", "diff", "--numstat", "--", "vectors"], cwd=repo, capture_output=True, text=True).stdout
    # Added and removed lines. The first run (2026-12-29) counted added lines only and so missed the 22 lines
    # that the Manitoba switch removes; survivors_detail.py and its output supersede rules-survivors.jsonl.
    row["vector_files_changed"] = {x.split()[2]: int(x.split()[0]) + int(x.split()[1]) for x in d.splitlines() if x.split()[0].isdigit()}
    f.write_text(original)
    subprocess.run(["git", "checkout", "--", "TaxLean/Editions", "vectors"], cwd=repo, capture_output=True)
    with out.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
subprocess.run(["lake", "build", "oracle"], cwd=repo, capture_output=True)
