#!/usr/bin/env python3
"""E4a follow-up: the amount seeds with the PDOC tests regenerated.

seed_amounts.py runs gen_amounts.py and not gen_pdoc_tests.py. Step 6 of the procedure and CI
run both, and gen_pdoc_tests.py fills in the edition's basic claim amounts where a recorded case
gives none. For every seed that the first run's PDOC check did not reject, and that the amounts
generator accepts, this regenerates the PDOC tests. Where a test changes, it checks the changed
tests in Lean. The changed tests carry the claim amounts as literals, and `amounts_used` says
whether anything but a basic claim amount was seeded.

Usage: amounts_pdoc_regenerated.py <built clone at 9b64a2f> <folder with results-w*.jsonl> <out.jsonl>
Run `lake build TaxLean.Editions.Jan2027.Pdoc` in the clone first.
"""
import glob, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
repo, ev, out = map(os.path.abspath, sys.argv[1:4])
A = f"{repo}/amounts/2027-01.json"; P = f"{repo}/TaxLean/Editions/Jan2027/Pdoc.lean"
base, old = open(A).read(), open(P).read()
split = lambda s: re.findall(r"^example .*?(?=\n\n|\Z)", s, re.S | re.M)
known = set(split(old))
pre = re.sub(r"/-! ##.*", "", old[:old.index("\nexample ")])
seeds = [json.loads(l) for f in sorted(glob.glob(f"{ev}/results-w*.jsonl")) for l in open(f)]
rej = lambda s, c: bool(s["checks"].get(c, {}).get("rejects"))
todo = [s for s in seeds if not rej(s, "pdoc") and not rej(s, "generate")]
tmp = tempfile.mkdtemp(); jobs = []
try:
    for s in todo:
        d = json.loads(base)
        for e in s["edits"]:
            o = d; ks = e["path"].replace("[", ".").replace("]", "").split(".")
            for k in ks[:-1]: o = o[int(k)] if isinstance(o, list) else o[k]
            k = int(ks[-1]) if isinstance(o, list) else ks[-1]
            o[k] = type(o[k])(e["to"])
        open(A, "w").write(json.dumps(d))
        subprocess.run([sys.executable, "scripts/gen_pdoc_tests.py"], cwd=repo, check=True, capture_output=True)
        jobs.append((s, [x for x in split(open(P).read()) if x not in known]))
finally:
    open(A, "w").write(base); open(P, "w").write(old)
def check(job):
    s, ch = job
    paths = [e["path"] for e in s["edits"]]
    r = {"id": s["id"], "class": s["class"], "paths": paths, "changed_tests": len(ch), "failed_tests": 0, "pdoc_rejects": False}
    if ch:
        assert all(p == "federal.bpaMax" or re.fullmatch(r"provinces\.\w\w\.basic", p) for p in paths), paths
        f = f"{tmp}/{s['id']}.lean"; open(f, "w").write(pre + "\n\n" + "\n\n".join(ch) + "\n")
        o = subprocess.run(["lake", "env", "lean", "-DmaxErrors=100000", f], cwd=repo, capture_output=True, text=True)
        r["failed_tests"] = (o.stdout + o.stderr).count("proved that the proposition"); r["exit"] = o.returncode
        r["pdoc_rejects"] = o.returncode != 0 and r["failed_tests"] > 0
        r["first"] = next((l.split(": ", 1)[-1] for l in o.stdout.splitlines() if "error" in l), "")
    return r
with ThreadPoolExecutor(2) as ex, open(out, "w") as fh:
    for r in ex.map(check, jobs): fh.write(json.dumps(r) + "\n")
rs = [json.loads(l) for l in open(out)]
print(len(seeds), "seeds;", len(todo), "checked;", sum(r["changed_tests"] > 0 for r in rs), "change a test;", sum(r["pdoc_rejects"] for r in rs), "rejected")
