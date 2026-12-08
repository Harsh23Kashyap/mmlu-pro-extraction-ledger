"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


RULES = ("strict", "paper", "code_l2")


def project_models(pkg):
    scores = json.load(open(os.path.join(pkg, "results", "primary-2", "scores.json")))
    models = []
    for m in scores:
        if m.get("excluded"):
            continue
        models.append({
            "model": m["model"], "group": m["group"], "reported_pct": m.get("reported_pct"), "n": m["strict"]["n"],
            "rescue_pts": m["rescue_pts"], "unparsed_pct": m["unparsed_pct"],
            "rules": {r: {k: m[r][k] for k in ("correct", "accuracy_pct", "stage_counts", "stage_correct")} for r in RULES},
        })
    return models


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["models"] = project_models(PKG)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
