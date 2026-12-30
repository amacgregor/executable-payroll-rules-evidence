"""E4c follow-up 2, added after the run (not in the frozen plan): for a changed formula that passes every
check and changes no stored vector, is it a change that no check sees, or one that cannot change any answer?

    python3 formulas_differential.py <scratch clone> <clean built clone> <plan-formulas.json> <out dir> <seed id>...

One fixed set of requests (random seed 20261230) is made from the inputs of the stored vectors by changing
or adding one to three fields. The unchanged oracle answers them once; each changed oracle answers the
requests the unchanged one accepted, and the answers are compared.
"No difference found" is not a proof that the change is harmless: a boundary change (`≤` to `<`) differs only
at one exact amount, which random requests will almost never hit.
One oracle build at a time (the terminal has a 16 GiB memory limit).

With `--targeted` as the first seed argument, a second set is used (random seed 20261231), written after the
first set found a difference for only 3 of 19 seeds: it starts from the stored inputs that have a bonus, a
retroactive payment or pay that varies, half of them moved to Quebec, and changes three to six of the fields
those formulas read, with more small amounts. Output goes to differential-targeted.jsonl.

With `--modes`, a third set (random seed 20270101), written after the second also found nothing new: the
targeted requests again, four in five of them with "rules" set to a calculator's rules (pdoc, or webras in
Quebec), and two in five with the year-to-date pensionable or insurable earnings set so that this pay lands
exactly on the CPP or EI ceiling. Several of the changed formulas run only under a calculator's rules, and a
boundary change differs only at the exact amount. Output goes to differential-modes.jsonl.
"""
import glob, json, pathlib, random, re, subprocess, sys, time

repo, clean, plan_file, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
plan = {s["id"]: s for s in json.loads(plan_file.read_text())["seeds"]}
out.mkdir(exist_ok=True)
N = 40000
MONEY = ["I", "L", "F3", "F4", "B1", "F5BYTD", "LASTI", "F", "F2", "U1", "B", "PIYTD", "IEYTD", "D", "D1", "QPIPYTD", "HD",
         "F1", "K3", "K3P", "DT", "D2T", "FA", "RETRO", "TC", "TCP", "G1", "IYTD", "QM", "CSA1", "H1"]
PROVINCES = ["AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"]
EDITIONS = ["2024-01", "2025-01", "2025-07", "2026-01", "2026-07", "2027-01"]


def ask(root, reqs):
    r = subprocess.run([str(root / ".lake/build/bin/oracle")], input="".join(json.dumps(q) + "\n" for q in reqs),
                       capture_output=True, text=True)
    lines = r.stdout.splitlines()
    assert len(lines) == len(reqs), (len(lines), len(reqs), r.stderr[:300])
    return lines


def amount(rng):
    kind = rng.random()
    if kind < 0.15:
        return 0
    if kind < 0.35:
        return rng.randint(1, 5000)
    if kind < 0.8:
        return rng.randint(10000, 500000)
    return rng.randint(500000, 30000000)


def requests():
    rng = random.Random(20261230)
    pool = []
    for f in sorted(glob.glob(str(clean / "vectors/*.jsonl"))):
        for l in open(f):
            r = json.loads(l)
            if isinstance(r.get("input"), dict) and "province" in r["input"] and "edition" in r["input"]:
                pool.append(r["input"])
    made = []
    for _ in range(N):
        q = dict(rng.choice(pool))
        for _ in range(rng.randint(1, 3)):
            what = rng.random()
            if what < 0.7:
                q[rng.choice(MONEY)] = amount(rng)
            elif what < 0.8:
                q["province"] = rng.choice(PROVINCES)
            elif what < 0.9:
                q["edition"] = rng.choice(EDITIONS)
            else:
                q["P"] = rng.choice([12, 24, 26, 52])
        made.append(q)
    return made


def requests_targeted():
    rng = random.Random(20261231)
    fields = ["B", "B1", "F3", "F4", "F5BYTD", "LASTI", "L", "F", "G1", "CSA1", "H1", "I", "PIYTD", "IEYTD", "QPIPYTD", "TC", "TCP", "U1", "F2"]
    pool = []
    for f in sorted(glob.glob(str(clean / "vectors/*.jsonl"))):
        for l in open(f):
            r = json.loads(l)
            q = r.get("input")
            if isinstance(q, dict) and "province" in q and "edition" in q and any(k in q for k in ("B", "RETRO", "option2", "LASTI", "B1")):
                pool.append(q)
    made = []
    for _ in range(60000):
        q = dict(rng.choice(pool))
        if rng.random() < 0.5:
            q["province"] = "QC"
        for _ in range(rng.randint(3, 6)):
            k = rng.choice(fields + ["PR"])
            if k == "PR":
                q[k] = rng.randint(1, q.get("P", 26))
            else:
                size = rng.random()
                q[k] = rng.randint(0, 20000) if size < 0.3 else rng.randint(20000, 300000) if size < 0.7 else rng.randint(300000, 20000000)
        made.append(q)
    return made


def requests_modes():
    rng = random.Random(20270101)
    ceilings = {}
    for f in glob.glob(str(clean / "amounts/*.json")):
        d = json.loads(open(f).read())
        ceilings[pathlib.Path(f).stem] = (round(float(d["cpp"]["ympe"]) * 100), round(float(d["ei"]["maxInsurable"]) * 100))
    made = []
    for q in requests_targeted():
        if rng.random() < 0.8:
            q["rules"] = "webras" if q["province"] == "QC" and rng.random() < 0.5 else "pdoc"
        ympe, insurable = ceilings.get(q["edition"], (0, 0))
        pay = q.get("I", 0) if isinstance(q.get("I"), int) else 0
        bonus = q.get("B", 0) if isinstance(q.get("B"), int) else 0
        if rng.random() < 0.4:
            q["PIYTD"] = max(0, ympe - pay - (bonus if rng.random() < 0.5 else 0))
        if rng.random() < 0.4:
            q["IEYTD"] = max(0, insurable - pay - (bonus if rng.random() < 0.5 else 0))
        made.append(q)
    return made


TARGETED, MODES = "--targeted" in sys.argv, "--modes" in sys.argv
for flag in ("--targeted", "--modes"):
    if flag in sys.argv:
        sys.argv.remove(flag)
reqs = requests_modes() if MODES else requests_targeted() if TARGETED else requests()
NAME = "modes" if MODES else "targeted" if TARGETED else ""
N = len(reqs)
base = ask(clean, reqs)
accepted = [i for i, a in enumerate(base) if '"error"' not in a]
reqs, base = [reqs[i] for i in accepted], [base[i] for i in accepted]
(out / (f"requests-{NAME}-info.json" if NAME else "requests-info.json")).write_text(json.dumps({"made": N, "accepted_by_unchanged_oracle": len(reqs), "random_seed": 20270101 if MODES else 20261231 if TARGETED else 20261230, "with_rules": sum("rules" in q for q in reqs),
    "with_B": sum("B" in q for q in reqs), "with_RETRO": sum("RETRO" in q for q in reqs), "QC": sum(q["province"] == "QC" for q in reqs)}) + "\n")
results = out / (f"differential-{NAME}.jsonl" if NAME else "differential.jsonl")
done = {json.loads(l)["id"] for l in results.read_text().splitlines()} if results.exists() else set()

for sid in sys.argv[5:]:
    if sid in done:
        continue
    seed = plan[sid]
    path = repo / seed["file"]
    original = path.read_text()
    a = seed["at"]
    assert original[a:a + len(seed["old"])] == seed["old"], sid
    path.write_text(original[:a] + seed["new"] + original[a + len(seed["old"]):])
    t0 = time.time()
    row = {"id": sid, "op": seed["op"], "file": seed["file"], "definition": seed["definition"], "line": seed["line"],
           "old": seed["old"], "new": seed["new"], "kills": 0}
    while True:
        b = subprocess.run(["lake", "build", "oracle"], cwd=repo, capture_output=True, text=True)
        text = b.stdout + b.stderr
        if b.returncode == 0 or re.search(r"error: \S+\.lean:\d+:\d+", text) or "code 137" not in text or row["kills"] == 3:
            break
        row["kills"] += 1
        time.sleep(20)
    row["oracle_exit"] = b.returncode
    if b.returncode == 0:
        got = ask(repo, reqs)
        differ = [i for i, (x, y) in enumerate(zip(base, got)) if x != y]
        row["requests"], row["differ"] = len(reqs), len(differ)
        row["witnesses"] = []
        for i in differ[:3]:
            x, y = json.loads(base[i]), json.loads(got[i])
            row["witnesses"].append({"request": reqs[i], "changed": {k: [x.get(k), y.get(k)] for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)}})
    row["seconds"] = round(time.time() - t0, 1)
    path.write_text(original)
    with results.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
subprocess.run(["lake", "build", "oracle"], cwd=repo, capture_output=True)
