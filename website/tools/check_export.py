"""Check an exported ledger file against the site's data.json: provenance, claim ids, and every count."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STAGES = ("first", "second", "last_letter", "none")


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json next to the site")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append(f"unknown claim ids {exp.get('claim_ids')}")
    models = {m["model"]: m for m in data["models"]}
    ledgers = exp.get("ledgers") or []
    if len(ledgers) != 2:
        problems.append(f"expected 2 ledgers, found {len(ledgers)}")
    for led in ledgers:
        m = models.get(led.get("model"))
        if m is None:
            problems.append(f"unknown model {led.get('model')}")
            continue
        src = m["rules"].get(led.get("rule"))
        if src is None:
            problems.append(f"{m['model']}: unknown rule {led.get('rule')}")
            continue
        for key in ("correct", "accuracy_pct", "stage_counts", "stage_correct"):
            if led.get(key) != src[key]:
                problems.append(f"{m['model']}: {key} differs from data.json")
        if led.get("n") != m["n"] or led.get("group") != m["group"]:
            problems.append(f"{m['model']}: n or group differs")
        if sum(led["stage_counts"][s] for s in STAGES) != led["n"]:
            problems.append(f"{m['model']}: stage counts do not sum to n")
        if sum(led["stage_correct"][s] for s in STAGES) != led["correct"]:
            problems.append(f"{m['model']}: stage correct counts do not sum to correct")
        if abs(round(100 * led["correct"] / led["n"], 3) - led["accuracy_pct"]) > 0.0015:
            problems.append(f"{m['model']}: accuracy does not equal correct over n")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(ledgers)} ledgers)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
