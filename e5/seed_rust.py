"""E5: the same classes of error, seeded in a library that follows the reference (payroll-ca-rs).

    python3 seed_rust.py plan <payroll-ca-rs> <plan.json>
    python3 seed_rust.py run  <payroll-ca-rs copy> <plan.json> <out.jsonl> <worker> <workers>

`run` needs PAYROLL_SPEC_VECTORS_DIR (the reference's vectors) and PAYROLL_ORACLE (its oracle binary).

The question is the reader's: they keep an implementation, not the reference. If their copy has one of
these errors, do the reference's vectors catch it? Does the comparison with the oracle on random requests?

The plan is written before any seeded run. It consults nothing about the tests.

  A  Stale amount. In src/data/amounts.rs, every number of the 2027-01 edition that differs from the number
     in the same place of the 2026-07 edition, put back to the 2026-07 value. Exhaustive.
  B  Transcription error. SAMPLE_B numbers of the 2027-01 edition: one digit changed, two digits swapped,
     or the number multiplied or divided by ten.
  C  Misplaced amount. SAMPLE_C pairs of neighbouring, different numbers of the 2027-01 edition, swapped.
  H  Misread formula, in src/rules/*.rs outside the tests: boundary, operator, lesser, dropped term, variable.
  F  Rounding: round_div -> fdiv (round down), cent_up -> round_div.
     SAMPLE of each kind of H and F.

Class D (an amount left out) is not seeded: a missing field does not compile in Rust.

Each seed runs the library's whole test suite once (`cargo test --no-fail-fast`), with the oracle comparison
on. The result says, for each test program, which tests failed, so that each check can be read alone:
  vectors       tests/*.rs that read the reference's vectors
  differential  tests/differential*.rs: random requests against the oracle
  unit          the library's own unit tests, and doc tests
"""
import json, os, pathlib, random, re, subprocess, sys, time

RNG_SEED = 20261229
SAMPLE, SAMPLE_B, SAMPLE_C = 10, 30, 20
NUM = re.compile(r"(?<![\w.])-?\d[\d_]*(?![\w.])")


def edition_block(text, name):
    """(start, end) offsets of the `Edition { id: "<name>", ... }` block of EDITIONS."""
    at = text.index(f'id: "{name}"')
    start = text.rindex("Edition {", 0, at)
    depth, i = 0, start + len("Edition ")
    while True:
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return start, i + 1
        i += 1


def numbers(text, start, end):
    """Every number of a block, with its offset. The `id` and `effective` lines are left out."""
    out = []
    pos = start
    for line in text[start:end].splitlines(keepends=True):
        if not re.match(r"\s*(id|effective):", line):
            out += [(pos + m.start(), m[0]) for m in NUM.finditer(line)]
        pos += len(line)
    return out


def amount_seeds(repo, rng):
    rel = "src/data/amounts.rs"
    text = (repo / rel).read_text()
    old = numbers(text, *edition_block(text, "2026-07"))
    new = numbers(text, *edition_block(text, "2027-01"))
    assert len(old) == len(new), "the two editions do not have the same shape"
    seeds = []

    def add(cls, kind, edits):
        seeds.append({"class": cls, "op": kind, "file": rel,
                      "edits": [{"at": at, "line": text.count("\n", 0, at) + 1, "old": o, "new": n} for at, o, n in edits]})

    for (_, o), (at, n) in zip(old, new):
        if o != n:
            add("A", "A stale", [(at, n, o)])
    pool = [(at, n) for at, n in new if len(n.replace("_", "").lstrip("-")) >= 2]
    for k, (at, n) in enumerate(rng.sample(pool, SAMPLE_B)):
        digits = n.replace("_", "")
        changed = digits
        kind = ("digit", "swap", "shift")[k % 3]
        if kind == "digit":
            i = rng.randrange(len(digits))
            d = rng.choice([c for c in "0123456789" if c != digits[i] and not (i == 0 and c == "0")])
            changed = digits[:i] + d + digits[i + 1:]
        elif kind == "swap":
            places = [i for i in range(len(digits) - 1) if digits[i] != digits[i + 1] and not (i == 0 and digits[1] == "0")]
            if not places:
                kind, changed = "shift", digits + "0"
            else:
                i = rng.choice(places)
                changed = digits[:i] + digits[i + 1] + digits[i] + digits[i + 2:]
        if kind == "shift":
            changed = digits + "0" if rng.random() < 0.5 or digits[-1] != "0" else digits[:-1]
        add("B", f"B {kind}", [(at, n, changed)])
    pairs = [(a, b) for a, b in zip(new, new[1:]) if a[1] != b[1]]
    for (at1, n1), (at2, n2) in rng.sample(pairs, SAMPLE_C):
        add("C", "C neighbours swapped", [(at1, n1, n2), (at2, n2, n1)])
    return seeds


def formula_sites(repo):
    every = []
    for path in sorted((repo / "src/rules").glob("*.rs")):
        text = path.read_text()
        code_end = text.find("#[cfg(test)]")
        code_end = len(text) if code_end < 0 else code_end
        pos, fn = 0, None
        lines = text[:code_end].splitlines(keepends=True)
        # The fields each function reads from each value, for the `variable` kind.
        current, by_fn = None, {}
        for line in lines:
            m = re.match(r"\s*(pub(\([a-z]+\))?\s+)?(const\s+)?fn\s+(\w+)", line)
            if m:
                current = m[4]
            if current and not line.lstrip().startswith("//"):
                for v, f in re.findall(r"(?<![\w.])([a-z]\w*)\.([a-z_]\w*)(?![\w(])", line):
                    by_fn.setdefault(current, {}).setdefault(v, set()).add(f)
        for line in lines:
            m = re.match(r"\s*(pub(\([a-z]+\))?\s+)?(const\s+)?fn\s+(\w+)", line)
            if m:
                fn = m[4]
            stripped = line.lstrip()
            if fn and not stripped.startswith(("//", "use ", "#[")) and not m:
                code = line.split("//")[0]

                def add(op, a, b, new, choices=None):
                    every.append({"class": op[0], "op": op, "file": str(path.relative_to(repo)), "function": fn,
                                  "edits": [{"at": pos + a, "line": text.count("\n", 0, pos + a) + 1, "old": code[a:b], "new": new}],
                                  "choices": choices})

                for a, b in ((" <= ", " < "), (" < ", " <= "), (" >= ", " > "), (" > ", " >= ")):
                    for s in re.finditer(re.escape(a), code):
                        add("H boundary", s.start(), s.end(), b)
                for a, b in ((" + ", " - "), (" - ", " + ")):
                    for s in re.finditer(re.escape(a), code):
                        add("H operator", s.start(), s.end(), b)
                for a, b in ((".min(", ".max("), (".max(", ".min(")):
                    for s in re.finditer(re.escape(a), code):
                        add("H lesser", s.start(), s.end(), b)
                for s in re.finditer(r" [+-] [a-z_][\w.]*(?=\)|,|;| [+-] )", code):
                    add("H dropped", s.start(), s.end(), "")
                for s in re.finditer(r"(?<![\w.])([a-z]\w*)\.([a-z_]\w*)(?![\w(])", code):
                    others = sorted(by_fn.get(fn, {}).get(s[1], set()) - {s[2]})
                    if others:
                        add("H variable", s.start(), s.end(), None, [f"{s[1]}.{f}" for f in others])
                for a, b in (("round_div(", "crate::arith::fdiv("), ("cent_up(", "round_div(")):
                    for s in re.finditer(rf"(?<![\w:]){re.escape(a)}", code):
                        add("F rounding", s.start(), s.end(), b)
            pos += len(line)
    return every


def plan(repo):
    rng = random.Random(RNG_SEED)
    seeds = amount_seeds(repo, rng)
    every = formula_sites(repo)
    counts = {}
    for op in sorted({s["op"] for s in every}):
        pool = [s for s in every if s["op"] == op]
        counts[op] = len(pool)
        for s in rng.sample(pool, min(SAMPLE, len(pool))):
            choices = s.pop("choices")
            if s["edits"][0]["new"] is None:
                s["edits"][0]["new"] = rng.choice(choices)
            seeds.append(s)
    for i, s in enumerate(seeds):
        s.pop("choices", None)
        s["id"] = f"R{s['class']}{i:03d}"
    return seeds, counts


def group(program):
    if program.startswith("tests/differential"):
        return "differential"
    if program.startswith("tests/"):
        return "vectors"
    return "unit"


def run(repo, seeds, out, worker, workers):
    for name in ("PAYROLL_SPEC_VECTORS_DIR", "PAYROLL_ORACLE"):
        assert os.path.exists(os.environ[name]), name
    done = {json.loads(line)["id"] for line in out.read_text().splitlines()} if out.exists() else set()
    for n, seed in enumerate(seeds):
        if n % workers != worker or seed["id"] in done:
            continue
        path = repo / seed["file"]
        original = path.read_text()
        text = original
        for e in sorted(seed["edits"], key=lambda e: -e["at"]):
            assert text[e["at"]:e["at"] + len(e["old"])] == e["old"], seed["id"]
            text = text[:e["at"]] + e["new"] + text[e["at"] + len(e["old"]):]
        path.write_text(text)
        t0 = time.time()
        try:
            r = subprocess.run(["cargo", "test", "--no-fail-fast"], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1800)
            log, code = r.stdout, r.returncode
        except subprocess.TimeoutExpired as e:
            log, code = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
        path.write_text(original)
        program, failed, ran = None, {}, 0
        for line in log.splitlines():
            m = re.match(r"\s+Running (unittests )?(\S+)", line)
            if m:
                program, ran = m[2], ran + 1
            elif re.match(r"\s+Doc-tests", line):
                program, ran = "doc-tests", ran + 1
            m = re.match(r"test (.+?) \.\.\. FAILED", line)
            if m and program:
                failed.setdefault(program, []).append(m[1])
        compiled = ran > 0
        caught = sorted({group(p) for p in failed})
        result = {"id": seed["id"], "class": seed["class"], "op": seed["op"], "file": seed["file"], "function": seed.get("function"),
                  "edits": seed["edits"], "exit": code, "seconds": round(time.time() - t0, 1), "compiled": compiled,
                  "caught_by": caught if compiled else ["compiler"], "failed": failed,
                  "compile_error": "" if compiled else next((l[:200] for l in log.splitlines() if l.startswith("error")), "")}
        with out.open("a") as fh:
            fh.write(json.dumps(result, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    mode, repo, plan_file = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    if mode == "plan":
        seeds, counts = plan(repo)
        plan_file.write_text(json.dumps({"formula_sites": counts, "seeds": seeds}, indent=1, ensure_ascii=False) + "\n")
        from collections import Counter
        print("formula sites:", counts)
        print(len(seeds), "seeds:", dict(sorted(Counter(s["op"] for s in seeds).items())))
    else:
        run(repo, json.loads(plan_file.read_text())["seeds"], pathlib.Path(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
