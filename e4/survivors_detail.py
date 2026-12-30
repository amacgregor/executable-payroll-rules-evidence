"""E4b follow-up 2, added after survivors_rules.py: what exactly changes for the surviving rule switches.

    python3 survivors_detail.py <scratch clone> <clean built clone> <plan-rules.json> <out dir> <seed id>...

For each seed: apply it, rebuild the oracle, regenerate the vectors, save the diff of vectors/ and ask
both oracles (changed and unchanged) a few probe requests. Not a check, and not in the frozen plan.
"""
import json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from seed_amounts import drop, put

repo, clean, plan_file, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], pathlib.Path(sys.argv[4])
plan = {s["id"]: s for s in json.load(open(plan_file))}
out.mkdir(exist_ok=True)

# Per-period income in cents, 26 periods, no claim amount given. 1,000,000 is $260,000 a year.
PROBES = {"MB": [{"province": "MB", "P": 26, "I": i} for i in (200000, 800000, 1000000, 1600000, 2000000)],
          "QC": [{"province": "QC", "P": p, "I": i} for p in (26, 52, 12) for i in (200000, 600000)]}


def sh(*cmd, cwd=repo):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def ask(root, reqs):
    r = subprocess.run([str(root / ".lake/build/bin/oracle")], input="".join(json.dumps(q) + "\n" for q in reqs),
                       capture_output=True, text=True)
    return [json.loads(l) for l in r.stdout.splitlines()]


for sid in sys.argv[5:]:
    seed = plan[sid]
    f = repo / f"amounts/{seed['edition']}.json"
    original = f.read_text()
    data = json.loads(original)
    for e in sorted(seed["edits"], key=lambda e: e["path"], reverse=True):
        drop(data, e["path"]) if e["to"] is None else put(data, e["path"], e["to"])
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    row = {"id": sid, "edition": seed["edition"], "edits": seed["edits"]}
    row["gen"] = sh("python3", "scripts/gen_amounts.py").returncode
    row["oracle"] = sh("lake", "build", "oracle").returncode
    row["export"] = sh("python3", "scripts/export_vectors.py").returncode
    (out / f"{sid}-vectors.diff").write_text(sh("git", "diff", "--", "vectors").stdout)
    row["numstat"] = sh("git", "diff", "--numstat", "--", "vectors").stdout.splitlines()
    key = "MB" if "MB" in seed["edits"][0]["path"] else "QC"
    reqs = [{"edition": seed["edition"], **q} for q in PROBES[key]]
    a, b = ask(clean, reqs), ask(repo, reqs)
    row["probes"] = [{"request": q, "unchanged": x, "changed": y, "differs": x != y} for q, x, y in zip(reqs, a, b)]
    f.write_text(original)
    sh("git", "checkout", "--", "TaxLean/Editions", "vectors")
    with (out / "survivors-detail.jsonl").open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
sh("lake", "build", "oracle")
