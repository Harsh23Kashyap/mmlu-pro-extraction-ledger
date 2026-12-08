"""Compare the clean rerun (results/rerun-primary) with the primary run (results/primary-2) by PROTOCOL.md's rerun rule.

Every per-model field must match exactly; the primary difference must match to 1e-9 points. Progress timestamps are excluded.
Writes results/rerun.json and refuses to overwrite it.
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = os.path.join(PKG, "results", "primary-2"), os.path.join(PKG, "results", "rerun-primary")
OUT = os.path.join(PKG, "results", "rerun.json")


def flat(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{prefix}[{i}]")
    else:
        yield prefix, x


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    diffs, compared = [], []
    for fname in ("scores.json", "analysis.json"):
        fa, fb = dict(flat(json.load(open(os.path.join(A, fname))))), dict(flat(json.load(open(os.path.join(B, fname)))))
        for k in sorted(set(fa) | set(fb)):
            compared.append(f"{fname}:{k}")
            va, vb = fa.get(k, "<missing>"), fb.get(k, "<missing>")
            if k == "diff_base_minus_tuned" and isinstance(va, float) and isinstance(vb, float):
                ok = abs(va - vb) <= 1e-9
            else:
                ok = va == vb
            if not ok:
                diffs.append({"field": f"{fname}:{k}", "primary": va, "rerun": vb})
    ma = [json.loads(l)["model"] for l in open(os.path.join(A, "progress.jsonl"))]
    mb = [json.loads(l)["model"] for l in open(os.path.join(B, "progress.jsonl"))]
    if ma != mb:
        diffs.append({"field": "progress.jsonl:model order", "primary": ma, "rerun": mb})
    rec = {"label": "clean rerun",
           "environment": "same interpreter and locked environment as the primary run (no new environment build); "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so no existing bytecode is read, "
                          "PYTHONNOUSERSITE=1, python3 -B; fresh output directory results/rerun-primary",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 "
                        "PYTHONPYCACHEPREFIX=/tmp/s220-nopyc PYTHONNOUSERSITE=1 python3 -B "
                        "./scripts/run_primary.py "
                        "./results/rerun-primary",
                        "python3 -B validate/compare_rerun.py"],
           "methods_rerun": ["strict (control)", "paper", "code_l2", "code_l2_optcount", "primary analysis", "secondary measures"],
           "inputs": {f"results/primary-2/{f}": sha(os.path.join(A, f)) for f in ("scores.json", "analysis.json")}
           | {f"results/rerun-primary/{f}": sha(os.path.join(B, f)) for f in ("scores.json", "analysis.json")},
           "compared": ["results/*/scores.json: every field of every model record", "results/*/analysis.json: every field",
                        "progress.jsonl: model order"],
           "n_fields_compared": len(compared),
           "excluded_fields": ["progress.jsonl timestamps (t)", "wall time"],
           "tolerances": {"analysis.json:diff_base_minus_tuned": 1e-9, "all other fields": "exact"},
           "matched": not diffs, "differences": diffs}
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; the first rerun record is never edited")
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_fields_compared": len(compared), "n_differences": len(diffs)}))


if __name__ == "__main__":
    main()
