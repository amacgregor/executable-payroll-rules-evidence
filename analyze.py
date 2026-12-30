"""E4, E5, E6: turn the seeded-run outputs into tables.

    python3 -I analyze.py <evidence dir>  > summary.md

Reads e4/results-w*.jsonl (amounts), e4/rules-w*.jsonl (rule switches and settings),
e4/formulas-w*.jsonl (formulas) and e5/results-r*.jsonl (the Rust library). Reads the plans too, and says
how many seeds of each plan have a result, so a table from a run that has not finished cannot pass for a
finished one.

Names of the checks, reference side:
  documents   scripts/check_amounts.py: every amount against the place that prints it
  generate    scripts/gen_amounts.py: the amounts file must have the shape the generator knows
  proofs      TaxLean.Editions.<edition>.Verified: the published constants agree with rates and thresholds
  PDOC        TaxLean.Editions.<edition>.Pdoc: the recorded results of CRA's calculator
  WebRAS      TaxLean.Editions.QuebecWebras: the recorded results of Revenu Québec's calculator
  rest        the rest of the library, built only when every check above passed

Not run on each seed: the CI steps "Vectors are up to date", "Test the oracle", "Check the schemas" and the
readiness check. For the seeds that pass the checks above, the follow-ups measure the first two
(e4/survivors-detail/, e4/formulas-followup-w*.jsonl).

A build that the kernel killed ("Lean exited with code 137", no Lean error) is not a result. Rule-switch
seeds are corrected from e4/rules-rerun-killed.jsonl; formula seeds from e4/formulas-followup-w*.jsonl.
"""
import collections, glob, json, pathlib, sys

ev = pathlib.Path(sys.argv[1])
CHECKS = [("amounts", "documents"), ("generate", "generate"), ("verified", "proofs"), ("pdoc", "PDOC"), ("webras", "WebRAS"), ("rest", "rest")]


def load(pattern):
    return [json.loads(l) for f in sorted(glob.glob(str(ev / pattern))) for l in open(f)]


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def done(results, plan):
    return f"{len(results)} of {len(plan)} seeds have a result" + ("" if len(results) == len(plan) else " — **RUN NOT FINISHED**")


def reference(results, key):
    """One row per group: how many seeds each check rejects, alone."""
    groups = collections.defaultdict(list)
    for r in results:
        groups[key(r)].append(r)
    rows, total = [], collections.Counter()
    for g in sorted(groups):
        rs = groups[g]
        c = collections.Counter()
        for r in rs:
            rej = {name for name, _ in CHECKS if r["checks"].get(name, {}).get("rejects")}
            for name in rej:
                c[name] += 1
            c["any"] += bool(rej)
            c["none"] += not rej
            c["only documents"] += rej == {"amounts"}
            c["not built"] += "verified" not in r["checks"]
            c["outside only"] += bool(rej) and rej <= {"pdoc", "webras"}
            c["calculators"] += bool(rej & {"pdoc", "webras"})
        total.update(c)
        total["n"] += len(rs)
        rows.append([g, len(rs)] + [c[n] for n, _ in CHECKS[:5]] + [c["any"], c["only documents"], c["calculators"], c["none"]])
    rows.append(["**all**", total["n"]] + [total[n] for n, _ in CHECKS[:5]] + [total["any"], total["only documents"], total["calculators"], total["none"]])
    head = ["seeded", "seeds"] + [label for _, label in CHECKS[:5]] + ["rejected by any", "by documents alone", "by a calculator's results", "by none"]
    return table(head, rows), total


print("# Seeded errors: what each check catches\n")
print("Written by `analyze.py` from the run outputs. Each check ran on its own for each seed, so a column counts what that check rejects with no help from the others.\n")

# ---------------------------------------------------------------- E4 amounts
plan = json.load(open(ev / "e4/plan.json"))
res = load("e4/results-w*.jsonl")
print("## E4a. Wrong amounts in the reference (`lean-payroll-ca@9b64a2f`, edition 2027-01)\n")
print(done(res, plan) + ".\n")
if res:
    t, total = reference(res, lambda r: f"{r['class']} {r['kind']}")
    print(t)
    only = [r for r in res if {n for n, _ in CHECKS if r["checks"].get(n, {}).get("rejects")} == {"amounts"}]
    print(f"**Rejected by the document comparison alone: {len(only)}.** With that check taken away, these pass the proofs and both calculators' recorded results:\n")
    print(table(["seed", "kind", "amount", "correct", "seeded"],
                [[r["id"], r["kind"], f"`{r['edits'][0]['path']}`", r["edits"][0].get("from"), r["edits"][0].get("to")] for r in sorted(only, key=lambda r: r["id"])]))
    gen = [r for r in res if r["checks"].get("generate", {}).get("rejects")]
    if gen:
        print(f"{len(gen)} seeds stop at the generator (the file no longer has a shape it knows), so the proofs and the calculators' results were not built for them.\n")
    missed = [r["id"] for r in res if not any(c.get("rejects") for c in r["checks"].values())]
    print(f"Seeds that every check passed: {len(missed)} {missed if missed else ''}\n")
    regen = load("e4/amounts-pdoc-regenerated.jsonl")
    if regen:
        newly = {r["id"] for r in regen if r["pdoc_rejects"]}
        for r in res:
            if r["id"] in newly:
                r["checks"]["pdoc"]["rejects"] = True
        print("### With the PDOC tests regenerated (use these figures)\n")
        print("The runs above did not run `gen_pdoc_tests.py` on the changed edition, as step 6 of the procedure and CI do. It writes the edition's basic claim amounts into the tests whose recorded case gives none. "
              f"`e4/amounts_pdoc_regenerated.py` regenerated the tests for the {len(regen)} seeds that PDOC results had not rejected and the generator accepts: {sum(r['changed_tests'] > 0 for r in regen)} change a test, and {len(newly)} are rejected ({', '.join(sorted(newly))}).\n")
        t, total = reference(res, lambda r: f"{r['class']} {r['kind']}")
        print(t)
        rej = [{n for n, _ in CHECKS if r["checks"].get(n, {}).get("rejects")} for r in res]
        print(f"Proofs and not a calculator's results: {sum('verified' in x and not x & {'pdoc', 'webras'} for x in rej)}. A calculator's results and not proofs: {sum('verified' not in x and bool(x & {'pdoc', 'webras'}) for x in rej)}. By documents alone: {', '.join(sorted(r['id'] for r, x in zip(res, rej) if x == {'amounts'}))}.\n")

# ---------------------------------------------------------------- E4 rules
plan = json.load(open(ev / "e4/plan-rules.json"))
res = load("e4/rules-w*.jsonl")
rerun = {r["id"]: r for r in load("e4/rules-rerun-killed.jsonl") if not r["killed"]}
killed_first = []
for r in res:
    rest = r["checks"].get("rest", {})
    if rest.get("rejects") and "code 137" in rest.get("first", ""):
        killed_first.append(r["id"])
        if r["id"] in rerun:
            rest["rejects"] = rerun[r["id"]]["build_exit"] != 0
print("## E4b. Rule switches and settings in the reference\n")
if killed_first:
    print("Builds the kernel killed in the first run, taken from the rerun (`e4/rules-rerun-killed.jsonl`): " + ", ".join(
        f"{i} ({'passes' if i in rerun and rerun[i]['build_exit'] == 0 else 'rejected' if i in rerun else 'NOT RERUN'})" for i in killed_first) + ".\n")
print(done(res, plan) + ".\n")
if res:
    t, _ = reference(res, lambda r: f"{r['class']} {r['kind']}")
    print(t)
    rows = []
    for r in sorted(res, key=lambda r: r["id"]):
        rej = [label for n, label in CHECKS if r["checks"].get(n, {}).get("rejects")]
        rows.append([r["id"], r["edition"], "; ".join(f"`{e['path']}` {e['from']} → {e['to']}" for e in r["edits"][:1]) + (" …" if len(r["edits"]) > 1 else ""), ", ".join(rej) or "**none**"])
    print(table(["seed", "edition", "change", "rejected by"], rows))
    det = load("e4/survivors-detail/survivors-detail.jsonl")
    if det:
        print("\nThe seeds that none of those checks rejected, applied again with the vectors regenerated (`e4/survivors_detail.py`, added after the run). "
              "The seeded runs did not include the repository's CI step \"Vectors are up to date\", which fails on any such difference.\n")
        rows = []
        for r in sorted(det, key=lambda r: r["id"]):
            files = []
            for x in r["numstat"]:
                a, d, f = x.split()
                if f.endswith(".jsonl"):
                    files.append(f"`{f.split('/')[-1]}` +{a} −{d}")
            rows.append([r["id"], r["edition"], f"`{r['edits'][0]['path']}`", "; ".join(files) or "none", "yes" if files else "no"])
        print(table(["seed", "edition", "change", "vector lines added and removed", "fails vector drift"], rows))

# ---------------------------------------------------------------- E4 formulas
plan = json.load(open(ev / "e4/plan-formulas.json"))
res = load("e4/formulas-w*.jsonl")
print("## E4c. Wrong formulas in the reference (`TaxLean/Rules/`)\n")
print(f"{plan['sites'] and sum(plan['sites'].values())} places where one of the changes applies; {plan['sample']} drawn of each kind with a fixed random seed.\n")
print(done(res, plan["seeds"]) + ".\n")


def recorded(module):
    return module.endswith(".Pdoc") or module.endswith("QuebecWebras")


follow = {}
for r in load("e4/formulas-followup-w*.jsonl"):
    if not r.get("killed") and (r["build_exit"] == 0 or r.get("error_lines")):
        follow[r["id"]] = r
diff = collections.defaultdict(lambda: {"requests": 0, "differ": 0, "sets": []})
for name, f in (("first", "differential.jsonl"), ("targeted", "differential-targeted.jsonl"), ("calculator rules and exact ceilings", "differential-modes.jsonl")):
    for r in load("e4/formulas-differential/" + f):
        if "differ" in r:
            d = diff[r["id"]]
            d["requests"] += r["requests"]
            d["differ"] += r["differ"]
            if r["differ"]:
                d["sets"].append(name)
# Follow-up 3 (`e4/settle_undetermined.py`): requests written by hand after reading each formula, aimed at the exact
# amount or the rule mix where the change can show.
settle = {r["id"]: r for r in load("e4/formulas-settle/settle.jsonl")}
MISS_PUBLISHED = "**missed: answers change under the published rules**"
MISS_CALC = "**missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`)"
MIX = "answers change only under a mix of departures that no named rule set uses"
UNUSED = "changes a value that the oracle never prints or calls"
NONE = "no effect on any answer"
# The reading of each seed that passes every CI step: from the witness requests on file, from reading the source,
# and for HM42 and HM53 from evaluating the changed definition in Lean (`e4/formulas-settle/method2.lean`).
READING = {
    "HM14": (MISS_PUBLISHED, "only when the year's pay and lump sums are exactly Quebec's basic amount: $528.43 of tax becomes $0"),
    "HM26": (MISS_PUBLISHED, ""), "HM45": (MISS_PUBLISHED, ""), "HM52": (MISS_PUBLISHED, ""),
    "FM09": (MISS_CALC, "Yukon, a retroactive payment whose share per period ends in half a cent: 1 cent, in 33 of 3,432 aimed requests"),
    "HM12": (MISS_CALC, ""), "HM19": (MISS_CALC, ""), "HM21": (MISS_CALC, ""),
    "HM17": (MISS_CALC, "only when `A1` is exactly $5,000: $90.00 of tax on a $600 retroactive payment becomes $0"),
    "HM13": (MIX, "`webrasRounding` on and `noFlatLump` off; `rules: webras` turns both on, so the test never runs there"),
    "HM48": (MIX, "as HM13"), "HM51": (MIX, "as HM13"),
    "HM27": (MIX, "`bonusStepCredit` with `LASTI`; `rules: pdoc` refuses `LASTI` (\"not in either calculator\"). 1 cent"),
    "HM25": (UNUSED, "`T` loses the employee's extra tax `L`; the oracle's `tax` and `netPay` do not use `T`"),
    "HM42": (UNUSED, "method 2 for a Quebec lump sum: nothing in `Payroll.lean` or `Oracle.lean` calls it. Evaluated in Lean, the tax on one lump sum goes from $554.48 to $752.50"),
    "HM53": (UNUSED, "method 2, as HM42: $138.80 becomes $70.00"),
    "HM11": (NONE, "`rising` is a property that proofs use, not a formula; the change asks that the first rate be above zero, and every table's is"),
    "HM16": (NONE, "both branches of Ontario's health premium give 0 at $20,000"),
    "HM18": (NONE, "both branches give $600 at $72,000"),
}
PASS_ALL = "passes every CI step measured (build, vector drift, exporter, oracle test)"
PASS_DRIFT = "passes the build; changes stored vectors, or the exporter or oracle test fails"


def classify(failed, own_module):
    own = own_module in failed
    rec, other = any(recorded(m) for m in failed), any(not recorded(m) for m in failed)
    if own:
        return "rejected in its own file (proof or example beside the formula)"
    if rec and other:
        return "rejected by proofs elsewhere and by a calculator's results"
    if rec:
        return "rejected by a calculator's results only"
    return "rejected by proofs or examples elsewhere only"


def formula_outcome(r):
    own = r["file"][:-5].replace("/", ".")
    if r["build_exit"] != 0 and r["failed_modules"]:
        return classify(r["failed_modules"], own)
    f = follow.get(r["id"])
    if f is None:
        return "passes the build; follow-up not run" if r["build_exit"] == 0 else "build killed, outcome unknown"
    if f["build_exit"] != 0:
        return classify([x[:-5].replace("/", ".") for x in f["error_files"]], own)
    clean = f["vector_lines_added"] == 0 and f["vector_lines_removed"] == 0 and f["export_exit"] == 0 and f["test_oracle_exit"] == 0
    return PASS_ALL if clean else PASS_DRIFT


if res:
    ops = sorted({r["op"] for r in res})
    outcomes = sorted({formula_outcome(r) for r in res})
    rows = [[o] + [sum(1 for r in res if r["op"] == op and formula_outcome(r) == o) for op in ops] + [sum(1 for r in res if formula_outcome(r) == o)] for o in outcomes]
    rows.append(["**seeds**"] + [sum(1 for r in res if r["op"] == op) for op in ops] + [len(res)])
    print(table(["outcome"] + ops + ["all"], rows))
    killed = sorted(r["id"] for r in res if r["build_exit"] != 0 and not r["failed_modules"])
    print(f"The first run recorded {len(killed)} seeds as failed builds with no module named. Those builds were killed by the kernel "
          f"(memory limit), and their outcome here is from the rerun, one build at a time: {', '.join(killed)}.\n")
    print("A change rejected in its own file stops the later modules from building, so the run cannot say whether a calculator's results would also have rejected it. "
          "A kill in the first run may also have hidden a failing module, so \"only\" is a lower bound on what rejects a seed.\n")
    surv = sorted((r for r in res if formula_outcome(r) in (PASS_ALL, PASS_DRIFT)), key=lambda r: (formula_outcome(r), r["id"]))
    if surv:
        print("The seeds that pass the build, with the oracle rebuilt and the vectors regenerated (`e4/formulas_followup.py`). "
              "\"Requests that differ\": of the requests the unchanged oracle accepts, how many the changed oracle answers differently "
              "(`e4/formulas_differential.py`, three request sets; run only for seeds that change no vector). None differing is not proof that a change is harmless.\n")
        rows = []
        for r in surv:
            f, d = follow[r["id"]], diff.get(r["id"]) if r["id"] in diff else None
            rows.append([r["id"], r["op"], f"`{r['file'].split('/')[-1]}` `{r['definition']}` line {r['line']}",
                         f"`{r['old'].strip()}` → `{r['new'].strip() or '(removed)'}`", f"+{f['vector_lines_added']} −{f['vector_lines_removed']}",
                         "passes" if f["export_exit"] == 0 else "fails", "passes" if f["test_oracle_exit"] == 0 else "fails",
                         f"{d['differ']} of {d['requests']}" + (f" ({', '.join(d['sets'])} set)" if d["sets"] else "") if d else "not run",
                         (f"{settle[r['id']]['differ']} of {settle[r['id']]['requests']}" if r["id"] in settle else "not run"),
                         (READING[r["id"]][0] + (": " + READING[r["id"]][1] if READING[r["id"]][1] else "")) if formula_outcome(r) == PASS_ALL else "vector drift or a later CI step rejects it"])
        print(table(["seed", "kind", "where", "change", "vector lines", "exporter", "oracle test", "generated requests that differ", "aimed requests that differ", "reading"], rows))
        allpass = [r for r in surv if formula_outcome(r) == PASS_ALL]
        assert all(r["id"] in READING for r in allpass), [r["id"] for r in allpass if r["id"] not in READING]
        # A reading of "missed" or "mix" needs a request on file; "no effect" and "unused" need none to differ.
        for r in allpass:
            shown = bool(diff.get(r["id"]) and diff[r["id"]]["differ"]) or bool(settle.get(r["id"], {}).get("differ"))
            assert shown == (READING[r["id"]][0] in (MISS_PUBLISHED, MISS_CALC, MIX)), r["id"]
        print(f"Of the {len(allpass)} that pass every step:\n")
        print(table(["reading", "seeds", "which"], [[k, sum(1 for r in allpass if READING[r["id"]][0] == k), ", ".join(r["id"] for r in allpass if READING[r["id"]][0] == k)]
                                                    for k in (MISS_PUBLISHED, MISS_CALC, MIX, UNUSED, NONE)]))
        print("\"Aimed requests\" (`e4/settle_undetermined.py`, 3,582 requests) were written by hand after reading each of the ten formulas that the generated "
              "requests left undetermined, so they are a search by someone who knew where to look. HM11, HM42 and HM53 were in that run as a control.\n")
    mods = collections.Counter(m for r in res for m in r["failed_modules"])
    print("Modules that failed in the first run, with the number of seeds: " + ", ".join(f"`{m}` {n}" for m, n in mods.most_common()) + "\n")

# ---------------------------------------------------------------- E5
plan_file = ev / "e5/plan.json"
if plan_file.exists():
    plan = json.load(open(plan_file))["seeds"]
    res = load("e5/results-r*.jsonl")
    print("## E5. The same classes in a library that follows the reference (`payroll-ca-rs@8267752`)\n")
    print(done(res, plan) + ".\n")
    print("`vectors`: the library's tests that read the reference's conformance vectors. `oracle`: 20,000 random requests compared with the reference's oracle, and the year-end comparisons. `own tests`: the library's unit and doc tests.\n")
    if res:
        groups = collections.defaultdict(list)
        for r in res:
            groups[r["op"]].append(r)
        rows, tot = [], collections.Counter()
        for g in sorted(groups):
            c = collections.Counter()
            for r in groups[g]:
                by = set(r["caught_by"])
                c["n"] += 1
                c["compiler"] += "compiler" in by
                c["vectors"] += "vectors" in by
                c["oracle"] += "differential" in by
                c["unit"] += "unit" in by
                c["vectors only"] += by == {"vectors"}
                c["oracle only"] += by == {"differential"}
                c["either"] += bool(by & {"vectors", "differential"})
                c["none"] += not by
            tot.update(c)
            rows.append([g] + [c[k] for k in ("n", "compiler", "vectors", "oracle", "unit", "either", "oracle only", "vectors only", "none")])
        rows.append(["**all**"] + [tot[k] for k in ("n", "compiler", "vectors", "oracle", "unit", "either", "oracle only", "vectors only", "none")])
        print(table(["seeded", "seeds", "does not compile", "vectors", "oracle", "own tests", "vectors or oracle", "oracle alone", "vectors alone", "nothing"], rows))
        miss = [r for r in res if not r["caught_by"]]
        if miss:
            print("Seeds that every test passed:\n")
            print(table(["seed", "kind", "where", "change"],
                        [[r["id"], r["op"], f"`{r['file'].split('/')[-1]}`" + (f" `{r['function']}`" if r.get("function") else "") + f" line {r['edits'][0]['line']}",
                          "; ".join(f"`{e['old'].strip()}` → `{e['new'].strip() or '(removed)'}`" for e in r["edits"])] for r in miss]))
