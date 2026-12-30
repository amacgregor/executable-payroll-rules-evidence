"""E4a again at lean-payroll-ca@f62c3b5, for the check that changed there: scripts/check_amounts.py.

    python3 amounts_recheck.py <clone at f62c3b5, not built> <plan.json> <old results-w*.jsonl dir> <out.jsonl>

The 239 seeds of the frozen plan are applied one at a time to amounts/2027-01.json, and the document
comparison is run on each. No Lean build: the proofs and calculator results were not rerun, because no
definition and no stored vector differs between 9b64a2f and f62c3b5 (brief, section 5).
"""
import glob, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from seed_amounts import put, drop, first_error, EDITION

repo, plan, old_dir, out = pathlib.Path(sys.argv[1]), json.loads(open(sys.argv[2]).read()), sys.argv[3], pathlib.Path(sys.argv[4])
old = {}
for f in glob.glob(old_dir + "/results-w*.jsonl"):
    for l in open(f):
        r = json.loads(l)
        old[r["id"]] = r["checks"]["amounts"]["rejects"]
f = repo / f"amounts/{EDITION}.json"
original = f.read_text()
base = subprocess.run(["python3", "scripts/check_amounts.py"], cwd=repo, capture_output=True, text=True)
assert base.returncode == 0, base.stdout + base.stderr
rows = []
try:
    for seed in plan:
        data = json.loads(original)
        for e in seed["edits"]:
            drop(data, e["path"]) if e["to"] is None else put(data, e["path"], e["to"])
        f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        r = subprocess.run(["python3", "scripts/check_amounts.py"], cwd=repo, capture_output=True, text=True)
        rows.append({"id": seed["id"], "class": seed["class"], "rejects": r.returncode != 0, "exit": r.returncode,
                     "first": first_error(r.stdout + r.stderr) if r.returncode else "", "rejected_at_9b64a2f": old.get(seed["id"])})
finally:
    f.write_text(original)
out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
print("seeds", len(rows), "rejected", sum(r["rejects"] for r in rows), "same as at 9b64a2f", sum(r["rejects"] == r["rejected_at_9b64a2f"] for r in rows),
      "tracebacks", sum("Traceback" in r["first"] for r in rows))
