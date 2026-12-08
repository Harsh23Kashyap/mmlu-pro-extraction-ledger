"""Development-slice baseline: re-score released outputs for the 3 dev models. Writes results/baseline/ once."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402
import cohort  # noqa: E402
import scoring  # noqa: E402

OUT = os.path.join(PKG, "results", "baseline")


def main():
    if os.path.exists(os.path.join(OUT, "baseline.json")):
        sys.exit("results/baseline/baseline.json exists; refusing to overwrite")
    progress = os.path.join(OUT, "progress.jsonl")
    os.makedirs(OUT, exist_ok=True)
    models = []
    for name in cohort.DEV_SLICE:
        fname, _, reported, group = cohort.entry(name)
        path = os.path.join(cohort.EVAL_DIR, fname)
        rows = scoring.dedupe(scoring.load_zip(path))
        rec = {"model": name, "file": fname, "file_sha256": integrity.sha256_file(path), "group": group,
               "reported_pct": reported, "n_rows": len(rows), "stored_pred_pct": scoring.stored_pred_accuracy(rows)}
        for rule in ("paper", "code_l2", "strict"):
            rec[rule] = scoring.score_rows(rows, rule)[0]
        rec["paper_minus_reported"] = round(rec["paper"]["accuracy_pct"] - reported, 3)
        models.append(rec)
        integrity.append_progress(progress, {"t": time.time(), "model": name, "done": True})
    order = [m["model"] for m in sorted(models, key=lambda m: -m["paper"]["accuracy_pct"])]
    summary = {
        "label": "released-output replay", "slice": "development", "models": models,
        "ordering_ours": order, "ordering_reported": cohort.DEV_SLICE,
        "ordering_match": order == cohort.DEV_SLICE,
        "max_abs_gap_pct": max(abs(m["paper_minus_reported"]) for m in models),
    }
    with integrity.open_new(os.path.join(OUT, "baseline.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: summary[k] for k in ("ordering_match", "max_abs_gap_pct")}))
    for m in models:
        print(m["model"], m["reported_pct"], m["stored_pred_pct"], m["paper"]["accuracy_pct"],
              m["code_l2"]["accuracy_pct"], m["strict"]["accuracy_pct"], m["paper"]["stage_counts"])


if __name__ == "__main__":
    main()
