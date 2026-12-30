"""E4, third plan: errors in the formulas themselves. Classes H and F.

    python3 mutate_rules.py plan <repo> <plan-formulas.json>
    python3 mutate_rules.py run  <repo> <plan-formulas.json> <out.jsonl> <worker> <workers>

A site is one place in the body of a `def` in TaxLean/Rules/*.lean where one of the
operators below applies. Definitions of type `Prop` are left out: they state what is
proved, and are not formulas. `plan` lists every site, then draws SAMPLE of each
operator with a fixed random seed. Nothing about the checks is consulted.

  H boundary     ≤ for <, < for ≤ (and ≥, >)
  H operator     + for -, - for +
  H lesser       min for max, max for min, `lesser` for max
  H dropped      one added or subtracted term removed
  H variable     one field of a record replaced by another field of the same record
  F rounding     roundDiv -> Int.fdiv (round down), centUp -> roundDiv, roundTwice -> roundDiv

`run` applies one mutant, runs `lake build TaxLean`, and records which modules failed and
where the first errors are. If the whole build passes it also regenerates the vectors and
counts how many stored results change. That count is not a check: stored vectors are
written from the rules, so a formula misread from the start would be in them too. It only
tells a mutant that changes some result from one that changes none.
"""
import json, pathlib, random, re, subprocess, sys, time

RNG_SEED = 20261229
SAMPLE = 10
START = re.compile(r"^(@\[[^\]]*\]\s*)?(private\s+|protected\s+)?(def|theorem|lemma|example|structure|inductive|instance|abbrev|"
                   r"namespace|end|open|section|macro|syntax|variable|set_option|attribute|class|deriving)\b|^/--|^/-!|^-/")


def bodies(text):
    """(first line, last line, body start offset, body end offset) of each non-Prop def."""
    lines = text.splitlines(keepends=True)
    offs, pos = [], 0
    for ln in lines:
        offs.append(pos)
        pos += len(ln)
    out, i, in_comment = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if in_comment:
            in_comment = "-/" not in ln
            i += 1
            continue
        if ln.startswith("/-") and "-/" not in ln:
            in_comment = True
            i += 1
            continue
        m = re.match(r"^(@\[[^\]]*\]\s*)?(private\s+|protected\s+)?def\s+(\S+)", ln)
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not START.match(lines[j]):
            j += 1
        while j > i + 1 and not lines[j - 1].strip():
            j -= 1
        chunk = "".join(lines[i:j])
        k = chunk.find(":=")
        if k >= 0 and not re.search(r":\s*Prop\s*$", chunk[:k].strip()):
            out.append({"name": m[3], "first": i + 1, "last": j, "start": offs[i] + k + 2, "end": offs[i] + len(chunk)})
        i = j
    return out


def sites(text, body):
    s, e = body["start"], body["end"]
    seg = text[s:e]
    found = []

    def add(op, a, b, new):
        found.append({"op": op, "at": s + a, "old": seg[a:b], "new": new})

    for a, b in ((" ≤ ", " < "), (" < ", " ≤ "), (" ≥ ", " > "), (" > ", " ≥ ")):
        for m in re.finditer(re.escape(a), seg):
            add("H boundary", m.start(), m.end(), b)
    for a, b in ((" + ", " - "), (" - ", " + ")):
        for m in re.finditer(re.escape(a), seg):
            add("H operator", m.start(), m.end(), b)
    for a, b in (("min", "max"), ("max", "min"), ("lesser", "max")):
        for m in re.finditer(rf"(?<![\w.]){a}(?=\s)", seg):
            add("H lesser", m.start(), m.end(), b)
    for m in re.finditer(r" [+-] [A-Za-z_][\w.']*(?=\)|\s*\n|\s+then\b|\s+else\b| [+-] )", seg):
        add("H dropped", m.start(), m.end(), "")
    fields = sorted(set(re.findall(r"(?<![\w.])([a-z]\w*)\.([a-zA-Z]\w*)(?![\w.(])", seg)))
    by_var = {}
    for v, f in fields:
        by_var.setdefault(v, []).append(f)
    for m in re.finditer(r"(?<![\w.])([a-z]\w*)\.([a-zA-Z]\w*)(?![\w.(])", seg):
        others = [f for f in by_var.get(m[1], []) if f != m[2]]
        if others:
            found.append({"op": "H variable", "at": s + m.start(), "old": m[0], "new": None, "choices": [f"{m[1]}.{f}" for f in others]})
    for a, b in (("roundDiv", "Int.fdiv"), ("centUp", "roundDiv"), ("roundTwice", "roundDiv")):
        for m in re.finditer(rf"(?<![\w.]){a}(?=\s)", seg):
            add("F rounding", m.start(), m.end(), b)
    return found


def plan(repo):
    rng = random.Random(RNG_SEED)
    every = []
    for path in sorted((repo / "TaxLean/Rules").glob("*.lean")):
        text = path.read_text()
        for body in bodies(text):
            for site in sites(text, body):
                site.update(file=str(path.relative_to(repo)), definition=body["name"], first=body["first"], last=body["last"],
                            line=text.count("\n", 0, site["at"]) + 1)
                every.append(site)
    counts, chosen = {}, []
    for op in sorted({s["op"] for s in every}):
        pool = [s for s in every if s["op"] == op]
        counts[op] = len(pool)
        for s in rng.sample(pool, min(SAMPLE, len(pool))):
            if s["new"] is None:
                s["new"] = rng.choice(s.pop("choices"))
            s.pop("choices", None)
            chosen.append(s)
    for i, s in enumerate(chosen):
        s["id"] = f"{s['op'][0]}M{i:02d}"
        s["class"] = s["op"][0]
    return chosen, counts


def module_of(path):
    return path[:-5].replace("/", ".")


def run(repo, seeds, out, worker, workers):
    done = {json.loads(line)["id"] for line in out.read_text().splitlines()} if out.exists() else set()
    for n, seed in enumerate(seeds):
        if n % workers != worker or seed["id"] in done:
            continue
        path = repo / seed["file"]
        original = path.read_text()
        a = seed["at"]
        assert original[a:a + len(seed["old"])] == seed["old"], seed["id"]
        path.write_text(original[:a] + seed["new"] + original[a + len(seed["old"]):])
        t0 = time.time()
        r = subprocess.run(["lake", "build", "TaxLean"], cwd=repo, capture_output=True, text=True)
        text = r.stdout + r.stderr
        errors = re.findall(r"error: (\S+\.lean):(\d+):\d+: (.*)", text)
        failed = sorted({module_of(f) for f, _, _ in errors})
        result = {"id": seed["id"], "class": seed["class"], "op": seed["op"], "file": seed["file"], "definition": seed["definition"],
                  "line": seed["line"], "first": seed["first"], "last": seed["last"], "old": seed["old"], "new": seed["new"],
                  "build_exit": r.returncode, "seconds": round(time.time() - t0, 1), "failed_modules": failed,
                  "errors": [{"file": f, "line": int(l), "message": m[:160]} for f, l, m in errors[:12]]}
        if r.returncode == 0:
            v = subprocess.run(["python3", "scripts/export_vectors.py"], cwd=repo, capture_output=True, text=True)
            d = subprocess.run(["git", "diff", "--numstat", "--", "vectors"], cwd=repo, capture_output=True, text=True)
            result["vectors_export_exit"] = v.returncode
            result["vectors_export_last"] = (v.stdout + v.stderr).strip().splitlines()[-1][:200] if (v.stdout + v.stderr).strip() else ""
            result["vector_lines_changed"] = sum(int(x.split()[0]) for x in d.stdout.splitlines() if x.split()[0].isdigit())
            subprocess.run(["git", "checkout", "--", "vectors"], cwd=repo, capture_output=True)
        path.write_text(original)
        with out.open("a") as fh:
            fh.write(json.dumps(result, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    mode, repo, plan_file = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    if mode == "plan":
        seeds, counts = plan(repo)
        plan_file.write_text(json.dumps({"sites": counts, "sample": SAMPLE, "seeds": seeds}, indent=1, ensure_ascii=False) + "\n")
        print("sites:", counts, "| chosen:", len(seeds))
    else:
        run(repo, json.loads(plan_file.read_text())["seeds"], pathlib.Path(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
