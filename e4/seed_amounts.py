"""E4: seed errors into amounts/2027-01.json and record which check rejects each.

    python3 seed_amounts.py plan <repo> <plan.json>
    python3 seed_amounts.py run  <repo> <plan.json> <out.jsonl> <worker> <workers>

`plan` writes the full seed list. It is deterministic: class A is every amount that
differs between the 2026-07 and 2027-01 editions, and classes B, C and D are drawn
with a fixed random seed. Nothing about the checks is consulted when choosing seeds.

`run` applies one seed at a time in <repo> (a built clone), runs each check on its
own, restores the files, and appends one JSON line per seed. Each check is run whether
or not an earlier one failed, so the result shows what every check catches alone.

Checks, in the order the repo's procedure runs them:
  amounts   scripts/check_amounts.py            every amount against the documents
  generate  scripts/gen_amounts.py              writes the edition's Amounts.lean
  verified  TaxLean.Editions.Jan2027.Verified   proofs tying the constants to rates and thresholds
  pdoc      TaxLean.Editions.Jan2027.Pdoc       recorded results of CRA's calculator
  webras    TaxLean.Editions.QuebecWebras       recorded results of Revenu Québec's calculator
  rest      lake build TaxLean                  everything else; run only when all of the above pass
"""
import json, pathlib, random, re, subprocess, sys, time

RNG_SEED = 20261229
EDITION, PREVIOUS = "2027-01", "2026-07"
NOT_AMOUNTS = re.compile(r"name|effective|source|creditFloor|calculator\..*|calculatorPE\..*|.*\.kind|"
                         r"quebec\.tax\.(source|workersByPeriod)")  # copied from scripts/check_amounts.py


def flat(d, p=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flat(v, f"{p}.{k}" if p else k))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            out.update(flat(v, f"{p}[{i}]"))
    else:
        out[p] = d
    return out


def steps(path):
    return [int(t[1:-1]) if t.startswith("[") else t for t in re.findall(r"[^.\[\]]+|\[\d+\]", path)]


def put(d, path, value):
    *head, last = steps(path)
    for s in head:
        d = d[s]
    d[last] = value


def drop(d, path):
    *head, last = steps(path)
    for s in head:
        d = d[s]
    del d[last]


def is_amount(path, value):
    return (not NOT_AMOUNTS.fullmatch(re.sub(r"\[\d+\]", "", path)) and not isinstance(value, bool)
            and re.fullmatch(r"-?\d+(\.\d+)?", str(value)) is not None)


def same_number(a, b):
    return float(a) == float(b)


def retype(original, text):
    return int(text) if isinstance(original, int) else text


def digit(rng, v):
    s = str(v)
    places = [i for i, c in enumerate(s) if c.isdigit()]
    for _ in range(50):
        i = rng.choice(places)
        c = rng.choice([x for x in "0123456789" if x != s[i]])
        t = s[:i] + c + s[i + 1:]
        if not same_number(t, s) and not (isinstance(v, int) and len(t) > 1 and t[0] == "0"):
            return retype(v, t)
    return None


def swap(rng, v):
    s = str(v)
    pairs = [i for i in range(len(s) - 1) if s[i].isdigit() and s[i + 1].isdigit() and s[i] != s[i + 1]]
    rng.shuffle(pairs)
    for i in pairs:
        t = s[:i] + s[i + 1] + s[i] + s[i + 2:]
        if not same_number(t, s) and not (isinstance(v, int) and t[0] == "0"):
            return retype(v, t)
    return None


def shift(rng, v):
    s = str(v)
    if isinstance(v, int):
        t = str(v * 10) if rng.random() < 0.5 or v % 10 else str(v // 10)
    elif "." in s:
        whole, frac = s.split(".")
        if rng.random() < 0.5 and len(frac) > 0:   # point one place to the right
            t = f"{whole}{frac[0]}.{frac[1:]}" if len(frac) > 1 else f"{whole}{frac}"
            t = t.lstrip("0") or "0"
            t = "0" + t if t.startswith(".") else t
        else:                                       # point one place to the left
            t = f"{whole[:-1] or '0'}.{whole[-1]}{frac}"
    else:
        t = s + "0"
    return None if same_number(t, s) else retype(v, t)


def plan(repo):
    rng = random.Random(RNG_SEED)
    new = json.loads((repo / f"amounts/{EDITION}.json").read_text())
    old = json.loads((repo / f"amounts/{PREVIOUS}.json").read_text())
    fn, fo = flat(new), flat(old)
    amounts = sorted(p for p, v in fn.items() if is_amount(p, v))
    changed = [p for p in amounts if p in fo and str(fo[p]) != str(fn[p])]
    unchanged = [p for p in amounts if p in fo and str(fo[p]) == str(fn[p])]
    seeds = []

    # A. Stale amount: every amount that changed, left at the previous edition's value.
    for p in changed:
        seeds.append({"class": "A", "kind": "stale", "edits": [{"path": p, "from": fn[p], "to": fo[p]}],
                      "note": "numerically equal, only the form differs" if same_number(fo[p], fn[p]) else ""})

    # B. Transcription error: 30 changed and 30 unchanged amounts, three kinds in turn.
    kinds = [("digit", digit), ("swap", swap), ("shift", shift)]
    for group, paths in (("changed", changed), ("unchanged", unchanged)):
        for n, p in enumerate(rng.sample(paths, 30)):
            name, f = kinds[n % 3]
            to = f(rng, fn[p])
            if to is None:
                name, to = "digit", digit(rng, fn[p])
            seeds.append({"class": "B", "kind": name, "group": group, "edits": [{"path": p, "from": fn[p], "to": to}], "note": ""})

    # C. Misplaced amount: 20 swaps between two provinces, 20 between neighbouring entries of one list.
    by_tail = {}
    for p in amounts:
        m = re.fullmatch(r"provinces\.([A-Z]{2})\.(.+)", p)
        if m:
            by_tail.setdefault(m[2], []).append(p)
    across = sorted((a, b) for ps in by_tail.values() for i, a in enumerate(ps) for b in ps[i + 1:] if not same_number(fn[a], fn[b]))
    within = sorted((p, q) for p in amounts for q in [re.sub(r"\[(\d+)\]$", lambda m: f"[{int(m[1]) + 1}]", p)]
                    if q != p and q in fn and is_amount(q, fn[q]) and not same_number(fn[p], fn[q]))
    for name, pairs in (("between provinces", across), ("neighbouring entries", within)):
        for a, b in rng.sample(pairs, 20):
            seeds.append({"class": "C", "kind": name, "note": "",
                          "edits": [{"path": a, "from": fn[a], "to": retype(fn[a], str(fn[b]))},
                                    {"path": b, "from": fn[b], "to": retype(fn[b], str(fn[a]))}]})

    # D. Missing wiring, the part that lives in the amounts file: 10 amounts left out.
    keyed = [p for p in amounts if not p.endswith("]")]
    for p in rng.sample(keyed, 10):
        seeds.append({"class": "D", "kind": "amount left out", "edits": [{"path": p, "from": fn[p], "to": None}], "note": ""})

    for i, s in enumerate(seeds):
        s["id"] = f"{s['class']}{i:03d}"
    return seeds


def sh(repo, *cmd, timeout=1800):
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=timeout)
        rc, text = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        rc, text = "timeout", ""
    return rc, round(time.time() - t0, 1), text


def first_error(text):
    for line in text.splitlines():
        if "error" in line or "but " in line or "prints" in line or "Traceback" in line:
            return line.strip()[:240]
    return text.strip().splitlines()[-1][:240] if text.strip() else ""


def run(repo, seeds, out, worker, workers):
    amounts_file = repo / f"amounts/{EDITION}.json"
    lean_file = "TaxLean/Editions/Jan2027/Amounts.lean"
    original = amounts_file.read_text()
    done = {json.loads(line)["id"] for line in out.read_text().splitlines()} if out.exists() else set()
    for n, seed in enumerate(seeds):
        if n % workers != worker or seed["id"] in done:
            continue
        data = json.loads(original)
        for e in seed["edits"]:
            if e["to"] is None:
                drop(data, e["path"])
            else:
                put(data, e["path"], e["to"])
        amounts_file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        result = {"id": seed["id"], "class": seed["class"], "kind": seed["kind"], "edits": seed["edits"], "note": seed.get("note", ""), "checks": {}}

        def record(name, rc, secs, text):
            result["checks"][name] = {"rejects": rc != 0, "exit": rc, "seconds": secs, "first": first_error(text) if rc != 0 else ""}

        record("amounts", *sh(repo, "python3", "scripts/check_amounts.py"))
        gen = sh(repo, "python3", "scripts/gen_amounts.py")
        record("generate", *gen)
        if gen[0] == 0:
            record("verified", *sh(repo, "lake", "build", "TaxLean.Editions.Jan2027.Verified"))
            record("pdoc", *sh(repo, "lake", "build", "TaxLean.Editions.Jan2027.Pdoc"))
            record("webras", *sh(repo, "lake", "build", "TaxLean.Editions.QuebecWebras"))
            if not any(c["rejects"] for c in result["checks"].values()):
                record("rest", *sh(repo, "lake", "build", "TaxLean", timeout=3600))
        amounts_file.write_text(original)
        subprocess.run(["git", "checkout", "--", lean_file, "TaxLean/Editions"], cwd=repo, capture_output=True)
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
