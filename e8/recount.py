"""E8: recount the calculator comparisons from the raw files, not from vectors/summary.json.

    python3 -I recount.py <lean-payroll-ca clone>  > recount.json

Sources:
  pdoc/<edition>/*.json        what was recorded from PDOC, one entry per request
  vectors/<edition>.jsonl      the compared PDOC cases; `departures` names the differences a case needs
  vectors/quebec-webras.jsonl  the same for WebRAS
  vectors/disagreements.json   the named differences
  vectors/summary.json         the repository's own counts, to compare with
"""
import collections, glob, json, pathlib, sys

repo = pathlib.Path(sys.argv[1])
editions = sorted(p.name for p in (repo / "pdoc").iterdir() if p.is_dir())
raw = collections.Counter()
for f in sorted(glob.glob(str(repo / "pdoc/*/*.json"))):
    for e in json.loads(pathlib.Path(f).read_text()):
        raw["recorded"] += 1
        if "err" in e:
            raw["refused: PDOC gave an error"] += 1
        elif e.get("fed") is None:
            raw["refused: no amounts returned"] += 1
        elif "knownDifference" in e:
            raw["answered, not explained (knownDifference)"] += 1
        else:
            raw["answered, compared"] += 1


def cases(name):
    lines = [json.loads(l) for l in (repo / "vectors" / name).read_text().splitlines()]
    return len(lines), sum(1 for c in lines if c.get("departures")), collections.Counter(d for c in lines for d in c.get("departures", []))


pdoc_n = pdoc_d = 0
used = collections.Counter()
for ed in editions:
    n, d, u = cases(f"{ed}.jsonl")
    pdoc_n, pdoc_d, used = pdoc_n + n, pdoc_d + d, used + u
web_n, web_d, web_u = cases("quebec-webras.jsonl")
named = json.loads((repo / "vectors/disagreements.json").read_text())
summary = json.loads((repo / "vectors/summary.json").read_text())["files"]
theirs = {k: v for k, v in summary.items() if v.get("checked against") in ("PDOC", "WebRAS")}
answered = raw["answered, compared"] + raw["answered, not explained (knownDifference)"] + web_n
out = {
    "editions": editions,
    "pdoc raw entries": dict(raw),
    "pdoc compared cases (vectors)": pdoc_n,
    "pdoc cases that need a named difference": pdoc_d,
    "webras compared cases": web_n,
    "webras cases that need a named difference": web_d,
    "compared, both calculators": pdoc_n + web_n,
    "need a named difference, both": pdoc_d + web_d,
    "answered by a calculator, both": answered,
    "reproduced of answered": f"{pdoc_n + web_n} of {answered}",
    "named differences in disagreements.json": len(named),
    "named differences used by a compared case": sorted(set(used) | set(web_u)),
    "summary.json agrees": {
        "pdoc cases": sum(v["cases"] for v in theirs.values() if v["checked against"] == "PDOC") == pdoc_n,
        "pdoc differing": sum(v["not the published result"] for v in theirs.values() if v["checked against"] == "PDOC") == pdoc_d,
        "webras cases": summary["quebec-webras.jsonl"]["cases"] == web_n,
        "webras differing": summary["quebec-webras.jsonl"]["not the published result"] == web_d,
    },
}
print(json.dumps(out, indent=1))
