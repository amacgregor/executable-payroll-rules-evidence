"""E4c, reading of the 32 changed formulas that the build rejects: which kind of evidence rejected each (Table 10).

    python3 -I e4/formulas_split.py <clone of lean-payroll-ca at 9b64a2f> <this evidence folder> > e4/formulas-split.md

Added after the runs; it reads their output and runs no build. Each recorded error has a file and a line. The script
finds the declaration that holds the line in the unchanged source and sorts it:

  type checker   the error is in the changed definition itself
  calculator     the file holds recorded results of PDOC or WebRAS
  fixed case     an `example` on one input, or one of the theorems in FIXED, which are decided for fixed inputs
  proof          any other theorem

CONSISTENCY is one `example` that says two published tables agree in every year, so it counts as a proof.
A module that fails stops the modules that import it, so all counts but the type checker's are lower bounds.
"""
import collections, glob, json, pathlib, re, sys

repo, ev = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
FIXED = {"bc_reduction_cliff", "bc_cliff_monthly", "jan_bc_reduction_no_cliff", "ei_ceiling_anomaly"}
CONSISTENCY = {("TaxLean/RL1.lean", 344)}
KINDS = ["F rounding", "H boundary", "H dropped", "H lesser", "H operator", "H variable"]
rows = lambda pat: [json.loads(l) for f in sorted(glob.glob(str(ev / pat))) for l in open(f)]
follow = {r["id"]: r for r in rows("e4/formulas-followup-w*.jsonl") if not r.get("killed") and r["build_exit"] != 0 and r.get("error_lines")}
recorded = lambda f: f.endswith("/Pdoc.lean") or f.endswith("QuebecWebras.lean")


def declaration(file, line):
    text = (repo / file).read_text().split("\n")
    for i in range(line - 1, -1, -1):
        m = re.match(r"(?:@\[.*?\] *)?(?:private |protected )*(theorem|lemma|example|def|abbrev|structure)\b *(\S*)", text[i])
        if m:
            # Annual.lean 59 is the end of a doc comment and the start of a theorem's attributes: look forward for it
            return m[1], m[2]


def kinds(seed, errors):
    out = set()
    for file, line in errors:
        if recorded(file):
            out.add("calculator"); continue
        what, name = declaration(file, line)
        if file == seed["file"] and seed["first"] <= line <= seed["last"] and what == "def":
            return {"type checker"}
        if what == "def":
            continue            # a knock-on error between two declarations; the theorem after it is in the list too
        if (file, line) in CONSISTENCY or (what == "theorem" and name not in FIXED):
            out.add("proof")
        else:
            out.add("fixed case")
    return out


table = collections.defaultdict(collections.Counter); seeds = {}
for r in rows("e4/formulas-w*.jsonl"):
    if r["build_exit"] != 0 and r["failed_modules"]:
        errors = [(e["file"], e["line"]) for e in r["errors"]]
        files = [m.replace(".", "/") + ".lean" for m in r["failed_modules"]]
    elif r["id"] in follow:
        files = follow[r["id"]]["error_files"]; errors = []
        assert all(recorded(f) for f in files), r["id"]
    else:
        continue
    k = kinds(r, errors) | ({"calculator"} if any(recorded(f) for f in files) else set())
    assert k, r["id"]
    if k == {"calculator"}: assert all(recorded(f) for f in files), (r["id"], files)
    seeds[r["id"]] = k; table[" and ".join(sorted(k))][r["op"]] += 1

print("# Changed formulas that the build rejects, by kind of evidence\n\nWritten by `formulas_split.py`.\n")
print("| Rejected by | " + " | ".join(KINDS) + " | all |\n|" + "---|" * (len(KINDS) + 2))
for k in sorted(table): print(f"| {k} | " + " | ".join(str(table[k][o]) for o in KINDS) + f" | {sum(table[k].values())} |")
print(f"| **all** | " + " | ".join(str(sum(t[o] for t in table.values())) for o in KINDS) + f" | {len(seeds)} |\n")
for k in ("proof", "fixed case", "calculator", "type checker"): print(f"- {k}: {sum(k in s for s in seeds.values())}")
print("\n| Seed | Rejected by |\n|---|---|")
for s in sorted(seeds): print(f"| {s} | {', '.join(sorted(seeds[s]))} |")
