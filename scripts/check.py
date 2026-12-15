#!/usr/bin/env python3
"""Validate the repo: data and specs against their JSON Schemas, spec coverage, Lean references, rendered files.

    pip install jsonschema   # the only dependency
    python3 scripts/check.py [--only <id> ...]

Exits 1 with a list of problems on failure. --only limits spec checks to some ids (for drafting; skips coverage).
"""
import argparse, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import render  # noqa: E402

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("check.py needs the jsonschema package: pip install jsonschema")


def load(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


def schema_errors(schema_file, obj, label):
    v = Draft202012Validator(load("schema", schema_file))
    return [f"{label}: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in v.iter_errors(obj)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="check only these spec ids")
    a = ap.parse_args(argv)
    errs = []
    data = load("data", "maxims.json")
    errs += schema_errors("maxims.schema.json", data, "data/maxims.json")
    maxims = data["maxims"]
    ids = [m["id"] for m in maxims]
    by_id = {m["id"]: m for m in maxims}
    if len(ids) != len(set(ids)):
        errs.append("data/maxims.json: duplicate maxim ids")
    if sum(m["in_the_42"] for m in maxims) != min(42, len(maxims)):
        errs.append("data/maxims.json: The 42 does not have 42 members")
    theorems = {t["name"]: t for t in load("lean", "theorems.json")["theorems"]}
    for m in maxims:
        for t in m["lean_theorems"]:
            if t not in theorems:
                errs.append(f"data/maxims.json: {m['id']}: unknown theorem {t}")

    specs = render.load_specs()
    todo = a.only or ids
    if not a.only:
        for i in ids:
            if i not in specs:
                errs.append(f"specs/{i}.json: missing (every maxim needs a spec)")
        for s in specs:
            if s not in by_id:
                errs.append(f"specs/{s}.json: no maxim with this id in data/maxims.json")
    eval_ids = set()
    for sid in todo:
        if sid not in specs:
            errs.append(f"specs/{sid}.json: missing")
            continue
        s, lab = specs[sid], f"specs/{sid}.json"
        errs += schema_errors("spec.schema.json", s, lab)
        if s.get("id") != sid:
            errs.append(f"{lab}: id {s.get('id')!r} does not match the file name")
        m = by_id.get(sid)
        if not m:
            continue
        refs = s.get("lean_refs", [])
        for t in refs:
            if t not in theorems:
                errs.append(f"{lab}: lean_refs: {t} is not in lean/theorems.json")
            elif sid not in theorems[t]["maxims"]:
                errs.append(f"{lab}: lean_refs: {t} does not model {sid} (its maxims: {theorems[t]['maxims']})")
        if m["lean_modelled"] and not refs:
            errs.append(f"{lab}: this maxim is in the Lean model; list its theorems in lean_refs")
        if not m["lean_modelled"] and refs:
            errs.append(f"{lab}: lean_refs given but this maxim is not in the Lean model")
        for c in s.get("conflicts", []):
            w = c.get("with")
            if w not in by_id:
                errs.append(f"{lab}: conflicts: unknown maxim {w}")
            elif w == sid:
                errs.append(f"{lab}: conflicts: a maxim cannot conflict with itself")
            for t in c.get("lean_refs", []):
                if t not in theorems:
                    errs.append(f"{lab}: conflicts with {w}: {t} is not in lean/theorems.json")
                elif not ({sid, w} & set(theorems[t]["maxims"])):
                    errs.append(f"{lab}: conflicts with {w}: {t} models neither maxim")
        for e in s.get("evaluations", []):
            if not e.get("id", "").startswith(sid + "-"):
                errs.append(f"{lab}: evaluation id {e.get('id')} must start with '{sid}-'")
            if e.get("id") in eval_ids:
                errs.append(f"{lab}: duplicate evaluation id {e.get('id')}")
            eval_ids.add(e.get("id"))
        blob = json.dumps(s, ensure_ascii=False)
        if "constitution" in blob.lower():
            errs.append(f"{lab}: do not describe this work as a constitution (see README scope)")

    if not a.only:
        files = render.render_all()
        for rel, txt in files.items():
            p = os.path.join(ROOT, rel)
            cur = open(p, encoding="utf-8").read() if os.path.exists(p) else None
            if cur != txt:
                errs.append(f"{rel}: out of date; run python3 scripts/render.py and commit the result")
        jl = os.path.join(ROOT, "evals", "scenarios.jsonl")
        if os.path.exists(jl):
            for n, line in enumerate(open(jl, encoding="utf-8"), 1):
                errs += schema_errors("eval.schema.json", json.loads(line), f"evals/scenarios.jsonl:{n}")
        for f in os.listdir(os.path.join(ROOT, "specs")):
            if f.endswith(".md") and f != "README.md" and f[:-3] not in by_id:
                errs.append(f"specs/{f}: stale rendered spec")
    if errs:
        print(f"{len(errs)} problem(s):")
        for e in errs:
            print(" -", e)
        return 1
    n = len(todo)
    print(f"OK: {len(maxims)} maxims, {n} specs checked, {len(eval_ids)} evaluation scenarios, {len(theorems)} Lean theorems known")
    return 0


if __name__ == "__main__":
    sys.exit(main())
