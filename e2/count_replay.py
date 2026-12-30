"""E2 part A: how many amounts the second operator typed, and whether they match (Table 4).

    python3 -I e2/count_replay.py <clone of lean-payroll-ca at 9b64a2f> <this evidence folder> > e2/count-replay.txt

`partA.log` compares every value in the file, 302, of which 34 are the Quebec block that was still copied from the
repository at that point; `partA-quebec.log` compares 301 after the Quebec entry. Both counts include settings that
are not amounts. Here the two entry scripts run on a marked copy of the July 2026 file, so a value that was typed can
be told from one that was kept.
"""
import json, pathlib, subprocess, sys, tempfile

clone, ev = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
july, repo = (json.loads((clone / f"amounts/{n}.json").read_text()) for n in ("2026-07", "2027-01"))


def leaves(x, p=()):
    for k, v in (x.items() if isinstance(x, dict) else enumerate(x)):
        yield from leaves(v, p + (k,)) if isinstance(v, (dict, list)) else [(p + (k,), v)]


def mark(x, tag):
    if isinstance(x, dict): return {k: mark(v, tag) for k, v in x.items()}
    if isinstance(x, list): return [mark(v, tag) for v in x]
    return f"{tag}:{x}"


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / "amounts").mkdir()
    (d / "amounts/2026-07.json").write_text(json.dumps(mark(july, "KEPT")))
    (d / "amounts/2027-01.json").write_text(json.dumps(mark(repo, "REPO")))
    git = ["git", "-c", "user.name=x", "-c", "user.email=x"]
    for c in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]): subprocess.run(git + c, cwd=d, check=True)
    for s in ("enter_2027_01.py", "enter_quebec_2027_01.py"): subprocess.run([sys.executable, "-I", ev / "e2" / s, "."], cwd=d, check=True)
    made = dict(leaves(json.loads((d / "amounts/2027-01.json").read_text())))
theirs, before = dict(leaves(repo)), dict(leaves(july))
values = {k: v for k, v in made.items() if k[0] not in ("name", "effective", "source") and k != ("quebec", "tax", "source")}
typed = {k: v for k, v in values.items() if not str(v).startswith(("KEPT:", "REPO:"))}
quebec = [k for k in typed if k[0] == "quebec"]
changed = [k for k in values if theirs[k] != before.get(k)]
print(f"values in the file, without its name, date and source notes: {len(values)}")
print(f"typed: {len(typed)} ({len(typed) - len(quebec)} from T4127, {len(quebec)} in the Quebec block)")
print(f"typed and different from the repository's file: {sum(str(typed[k]) != str(theirs[k]) for k in typed)}")
print(f"not typed (settings, such as which rule a province uses): {len(values) - len(typed)}")
print(f"changed since July 2026: {len(changed)}, of which typed: {sum(k in typed for k in changed)}")
