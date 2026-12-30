"""E4c follow-up 3, added after the run (not in the frozen plan): settle the ten changed formulas that pass
every CI step and showed no difference in 78,227 generated requests.

    python3 settle_undetermined.py <scratch clone> <clean built clone> <plan-formulas.json> <out dir>

The requests here were written by hand after reading each changed formula (see settle-undetermined.md).
Each is aimed at the one place where the change can show: the exact amount of a boundary, or the rule mix
that reaches the formula. So this is a search by someone who has read the code, not a blind test.
Every changed oracle answers every request, so a difference outside the aimed-at seed is also recorded.
HM11, HM42 and HM53 are in the list as a control: reading says no request can reach them.
One oracle build at a time (the terminal has a 16 GiB memory limit).
"""
import json, pathlib, re, subprocess, sys, time

repo, clean, plan_file, out = (pathlib.Path(a) for a in sys.argv[1:5])
plan = {s["id"]: s for s in json.loads(plan_file.read_text())["seeds"]}
SEEDS = ["FM09", "HM11", "HM13", "HM14", "HM17", "HM27", "HM42", "HM48", "HM51", "HM53"]
E = "2027-01"
BASIC = round(float(json.loads((clean / f"amounts/{E}.json").read_text())["quebec"]["tax"]["basic"]) * 100)
MODES = {"published": None, "pdoc": "pdoc", "webras": "webras", "webrasRounding only": ["webrasRounding"]}


def ask(root, reqs):
    r = subprocess.run([str(root / ".lake/build/bin/oracle")], input="".join(json.dumps(q) + "\n" for q in reqs),
                       capture_output=True, text=True)
    lines = r.stdout.splitlines()
    assert len(lines) == len(reqs), (len(lines), len(reqs), r.stderr[:300])
    return lines


def with_rules(q, rules):
    q = dict(q)
    if rules is not None:
        q["rules"] = rules
    return q


def requests():
    made = []  # (aimed at, note, request)

    # HM14 (published) and HM13 (WebRAS rounding without noFlatLump): the year's pay and lump sums are
    # exactly Quebec's basic amount. G1 + PR * I + B1 + B = BASIC, where PR is P when it is not given.
    for d in range(-3, 4):
        shapes = [{"P": 12, "I": 100000, "B": BASIC - 1200000 + d},
                  {"P": 12, "I": 100000, "B1": 50000, "B": BASIC - 1250000 + d},
                  {"P": 26, "I": 30000, "PR": 10, "G1": 480000, "B": BASIC - 780000 + d}]
        for s in shapes:
            for name, rules in MODES.items():
                made.append(("HM13 HM14", f"total is the basic amount {d:+d} cents; rules: {name}",
                             with_rules({"edition": E, "province": "QC", **s}, rules)))

    # HM48 (`+ B1` to `- B1`): B1 is above zero, and the total is just above the basic amount.
    # HM51 (`B` to `F4`): the lump sum alone takes the total above the basic amount, and F4 is 0.
    for name, rules in MODES.items():
        made.append(("HM48", f"earlier lump sums of $2,000, total $1 above the basic amount; rules: {name}",
                     with_rules({"edition": E, "province": "QC", "P": 12, "I": 100000, "B1": 200000, "B": BASIC - 1400000 + 100}, rules)))
        made.append(("HM51", f"lump sum of $8,000 on $12,000 of pay; rules: {name}",
                     with_rules({"edition": E, "province": "QC", "P": 12, "I": 100000, "B": 800000}, rules)))

    # HM17 (`A1 <= $5,000` to `<`): a retroactive payment with A1 exactly $5,000. The unchanged oracle
    # prints A1; F5BYTD then moves it to the limit.
    for prov in ("ON", "QC", "YT"):
        for name, rules in (("pdoc", "pdoc"), ("retroSpread only", ["retroSpread"])):
            base = {"edition": E, "province": prov, "P": 12, "I": 40000, "RETRO": 60000, "RETRON": 2, "rules": rules}
            a1 = json.loads(ask(clean, [base])[0]).get("A1")
            if a1 is None:
                continue
            for d in range(-3, 4):
                made.append(("HM17", f"{prov}, A1 is $5,000 {d:+d} cents; rules: {name}", {**base, "F5BYTD": a1 - 500000 + d}))

    # HM27 (`+ last` dropped from the annual EI premium of a bonus step): a bonus with no regular pay now,
    # so the estimate comes from LASTI. The formula runs only with the bonusStepCredit departure.
    for ed in ("2026-01", "2026-07", "2027-01", "2025-07"):
        for prov in ("ON", "QC"):
            for name, rules in (("published", None), ("pdoc", "pdoc"), ("bonusStepCredit only", ["bonusStepCredit"])):
                made.append(("HM27", f"{ed} {prov}, bonus with LASTI and no pay; rules: {name}",
                             with_rules({"edition": ed, "province": prov, "P": 26, "I": 0, "LASTI": 200000, "B": 500000}, rules)))

    # FM09 (half-up rounding of R / N to rounding down, Yukon only, with the retroYukon departure): R / N ends
    # in half a cent, and one period's income is under the Canada employment amount, where K4P follows it.
    for P in (26, 52):
        for I in (100000, 120000):
            for N in (2, 4, 12):
                for k in range(5000, 7000, 7):
                    made.append(("FM09", "Yukon, R / N ends in half a cent; rules: pdoc",
                                 {"edition": E, "province": "YT", "P": P, "I": I, "RETRO": N * k + N // 2, "RETRON": N, "rules": "pdoc"}))
    return made


made = requests()
base = ask(clean, [q for _, _, q in made])
refused = [(aim, note, q, json.loads(a)["error"]) for (aim, note, q), a in zip(made, base) if '"error"' in a]
kept = [(m, a) for m, a in zip(made, base) if '"error"' not in a]
out.mkdir(exist_ok=True)
(out / "requests.json").write_text(json.dumps({
    "made": len(made), "accepted_by_unchanged_oracle": len(kept), "basic_amount_cents": BASIC,
    "by_aim": {aim: sum(1 for (a, _, _), _ in kept if a == aim) for aim in sorted({a for (a, _, _), _ in kept})},
    "refused": [{"aimed_at": a, "note": n, "request": q, "error": e} for a, n, q, e in refused]}, indent=1, ensure_ascii=False) + "\n")
results = out / "settle.jsonl"
done = {json.loads(l)["id"] for l in results.read_text().splitlines()} if results.exists() else set()

for sid in SEEDS:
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
    try:
        while True:
            b = subprocess.run(["lake", "build", "oracle"], cwd=repo, capture_output=True, text=True)
            text = b.stdout + b.stderr
            if b.returncode == 0 or re.search(r"error: \S+\.lean:\d+:\d+", text) or "code 137" not in text or row["kills"] == 3:
                break
            row["kills"] += 1
            time.sleep(20)
        row["oracle_exit"] = b.returncode
        if b.returncode == 0:
            got = ask(repo, [q for (_, _, q), _ in kept])
            differ = [i for i, ((_, _, _), x) in enumerate(kept) if x != got[i]]
            row["requests"], row["differ"] = len(kept), len(differ)
            row["differ_by_aim"], row["differ_by_note"] = {}, {}
            for i in differ:
                aim, note = kept[i][0][0], kept[i][0][1]
                row["differ_by_aim"][aim] = row["differ_by_aim"].get(aim, 0) + 1
                mode = note.split("rules: ")[-1]
                row["differ_by_note"][mode] = row["differ_by_note"].get(mode, 0) + 1
            row["witnesses"] = []
            for i in differ[:4]:
                x, y = json.loads(kept[i][1]), json.loads(got[i])
                row["witnesses"].append({"note": kept[i][0][1], "request": kept[i][0][2],
                                         "changed": {k: [x.get(k), y.get(k)] for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)}})
    finally:
        path.write_text(original)
    row["seconds"] = round(time.time() - t0, 1)
    with results.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
subprocess.run(["lake", "build", "oracle"], cwd=repo, capture_output=True)
