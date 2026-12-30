"""E4, second plan: rule switches and settings in the amounts files. Classes E and G.

    python3 seed_rules.py plan <repo> <plan-rules.json>
    python3 seed_rules.py run  <repo> <plan-rules.json> <out.jsonl> <worker> <workers>

No randomness. The list is fixed by the repo's own history:

  E  Missed rule change. Every rule change between two editions (a difference in a
     non-amount setting of amounts/*.json, or a bracket added), put back to the value
     of the edition before, in the edition that introduced it.
  G  Outside declared coverage. docs/maintaining.md says the amounts check does not
     cover which rule a province has or the settings for the calculators. Each such
     setting of the 2027-01 edition is changed to another allowed value, and each
     calculator setting that changed in the past is put back in its edition.

Each seed runs through every check on its own, as in seed_amounts.py.
"""
import json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from seed_amounts import drop, put, flat, sh, first_error

DIRS = {"2024-01": "Jan2024", "2025-01": "Jan2025", "2025-07": "Jul2025", "2026-01": "Jan2026", "2026-07": "Jul2026", "2027-01": "Jan2027"}


def plan(repo):
    cur = {e: flat(json.loads((repo / f"amounts/{e}.json").read_text())) for e in DIRS}
    seeds = []

    def add(cls, kind, edition, edits):
        for e in edits:
            e["from"] = cur[edition].get(e["path"])
        seeds.append({"class": cls, "kind": kind, "edition": edition, "edits": edits, "note": ""})

    # E. Rule changes in the history, put back.
    add("E", "rule change put back", "2025-01", [{"path": "provinces.MB.claim.kind", "to": "fixed"}])
    add("E", "rule change put back", "2025-01", [{"path": "creditFloor", "to": False}])
    add("E", "rule change put back", "2025-01", [{"path": "quebec.tax.workersByPeriod", "to": False}])
    add("E", "rule change put back", "2025-07", [{"path": "provinces.AB.rule.kind", "to": "plain"}])
    add("E", "rule change put back", "2025-07", [{"path": "provinces.NS.claim.kind", "to": "slide"}])
    add("E", "new bracket left out", "2026-07", [{"path": f"provinces.PE.{k}[5]", "to": None} for k in ("A", "KP", "V")])

    # G. Which rule a province has, in the newest edition.
    for prov in ("AB", "BC", "ON", "YT"):
        add("G", "province rule", "2027-01", [{"path": f"provinces.{prov}.rule.kind", "to": "plain"}])
    add("G", "province claim rule", "2027-01", [{"path": "provinces.MB.claim.kind", "to": "fixed"}])
    add("G", "province claim rule", "2027-01", [{"path": "provinces.YT.claim.kind", "to": "fixed"}])
    add("G", "rule switch", "2027-01", [{"path": "creditFloor", "to": False}])
    add("G", "rule switch", "2027-01", [{"path": "quebec.tax.workersByPeriod", "to": False}])

    # G. Calculator settings, in the newest edition.
    add("G", "calculator setting", "2027-01", [{"path": "calculator.ceilingCredit", "to": False}])
    add("G", "calculator setting", "2027-01", [{"path": "calculator.bonusCppFloor", "to": "ignored"}])
    add("G", "calculator setting", "2027-01", [{"path": "calculator.bonusCppFloor", "to": "whole"}])
    add("G", "calculator setting", "2027-01", [{"path": "calculator.bonusInCppCeiling", "to": False}])
    add("G", "calculator setting", "2027-01", [{"path": "calculator.bonusEiPerPeriod", "to": True}])
    add("G", "calculator setting", "2027-01", [{"path": "calculator.commissionCppFloor", "to": False}])

    # G. Calculator settings that changed in the past, put back in their edition.
    add("G", "calculator setting put back", "2025-01", [{"path": "calculator.bonusCppFloor", "to": "whole"}])
    add("G", "calculator setting put back", "2025-01", [{"path": "calculator.ceilingCredit", "to": False}])
    add("G", "calculator setting put back", "2025-07", [{"path": "calculator.bonusInCppCeiling", "to": False}])
    add("G", "calculator setting put back", "2025-07", [{"path": "calculator.commissionCppFloor", "to": False}])
    add("G", "calculator setting put back", "2026-01", [{"path": "calculator.bonusCppFloor", "to": "ignored"}])
    add("G", "calculator setting put back", "2026-01", [{"path": "calculator.bonusEiPerPeriod", "to": True}])

    for i, s in enumerate(seeds):
        s["id"] = f"{s['class']}R{i:02d}"
    return seeds


def run(repo, seeds, out, worker, workers):
    done = {json.loads(line)["id"] for line in out.read_text().splitlines()} if out.exists() else set()
    for n, seed in enumerate(seeds):
        if n % workers != worker or seed["id"] in done:
            continue
        ed = seed["edition"]
        amounts_file = repo / f"amounts/{ed}.json"
        original = amounts_file.read_text()
        data = json.loads(original)
        # Delete list entries from the end so the indices stay valid.
        for e in sorted(seed["edits"], key=lambda e: e["path"], reverse=True):
            if e["to"] is None:
                drop(data, e["path"])
            else:
                put(data, e["path"], e["to"])
        amounts_file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        result = {"id": seed["id"], "class": seed["class"], "kind": seed["kind"], "edition": ed, "edits": seed["edits"], "checks": {}}

        def record(name, rc, secs, text):
            result["checks"][name] = {"rejects": rc != 0, "exit": rc, "seconds": secs, "first": first_error(text) if rc != 0 else ""}

        record("amounts", *sh(repo, "python3", "scripts/check_amounts.py"))
        gen = sh(repo, "python3", "scripts/gen_amounts.py")
        record("generate", *gen)
        if gen[0] == 0:
            record("verified", *sh(repo, "lake", "build", f"TaxLean.Editions.{DIRS[ed]}.Verified"))
            record("pdoc", *sh(repo, "lake", "build", f"TaxLean.Editions.{DIRS[ed]}.Pdoc"))
            record("webras", *sh(repo, "lake", "build", "TaxLean.Editions.QuebecWebras"))
            if not any(c["rejects"] for c in result["checks"].values()):
                record("rest", *sh(repo, "lake", "build", "TaxLean", timeout=3600))
        amounts_file.write_text(original)
        subprocess.run(["git", "checkout", "--", "TaxLean/Editions"], cwd=repo, capture_output=True)
        with out.open("a") as fh:
            fh.write(json.dumps(result, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    mode, repo, plan_file = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    if mode == "plan":
        seeds = plan(repo)
        plan_file.write_text(json.dumps(seeds, indent=1, ensure_ascii=False) + "\n")
        from collections import Counter
        print(len(seeds), "seeds:", dict(Counter(f"{s['class']} {s['kind']}" for s in seeds)))
    else:
        run(repo, json.loads(plan_file.read_text()), pathlib.Path(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
