"""Primary run on the sealed evaluation cohort. Checks the seal, refuses to overwrite, writes results/primary/."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402
import analysis  # noqa: E402
import cohort  # noqa: E402
import scoring  # noqa: E402

RULES = ("strict", "paper", "code_l2", "code_l2_optcount")


def score_model(name):
    fname, _, reported, group = cohort.entry(name)
    path = os.path.join(cohort.EVAL_DIR, fname)
    raw = scoring.load_zip(path)
    rows = scoring.dedupe(raw)
    rec = {"model": name, "file": fname, "file_sha256": integrity.sha256_file(path), "group": group,
           "reported_pct": reported, "n_raw": len(raw), "n_unique": len(rows)}
    if len(rows) != cohort.N_QUESTIONS:
        rec["excluded"] = f"{len(rows)} unique questions, expected {cohort.N_QUESTIONS}"
        return rec
    for rule in RULES:
        rec[rule] = scoring.score_rows(rows, rule)[0]
    rec["rescue_pts"] = round(rec["code_l2"]["accuracy_pct"] - rec["strict"]["accuracy_pct"], 3)
    rec["unparsed_pct"] = round(100.0 * rec["strict"]["stage_counts"]["none"] / len(rows), 3)
    return rec


def analyse(models):
    kept = [m for m in models if "excluded" not in m]
    base = [m["rescue_pts"] for m in kept if m["group"] == "base"]
    tuned = [m["rescue_pts"] for m in kept if m["group"] == "tuned"]
    diff = analysis.mean_diff(base, tuned)
    p_gt, p_lt = analysis.permutation_p(base, tuned)
    ci = analysis.bootstrap_ci(base, tuned)
    mech = analysis.spearman([m["unparsed_pct"] for m in kept], [m["rescue_pts"] for m in kept])
    out = {
        "n_base": len(base), "n_tuned": len(tuned), "mean_rescue_base": analysis.statistics.fmean(base),
        "mean_rescue_tuned": analysis.statistics.fmean(tuned), "diff_base_minus_tuned": diff,
        "p_one_sided_greater": p_gt, "p_one_sided_less": p_lt, "ci95": ci,
        "verdict": analysis.verdict(diff, p_gt, p_lt, ci),
        "mechanism_spearman_unparsed_vs_rescue": mech, "mechanism_pass": mech >= 0.5,
        "mean_unparsed_base": analysis.statistics.fmean([m["unparsed_pct"] for m in kept if m["group"] == "base"]),
        "mean_unparsed_tuned": analysis.statistics.fmean([m["unparsed_pct"] for m in kept if m["group"] == "tuned"]),
        "excluded": [m["model"] for m in models if "excluded" in m],
    }
    t2 = [m for m in kept if m["reported_pct"] is not None]
    if len(t2) >= 2:
        rep = [m["reported_pct"] for m in t2]
        out["table2_n"] = len(t2)
        out["kendall_paper_vs_table2"] = analysis.kendall_tau([m["paper"]["accuracy_pct"] for m in t2], rep)
        out["max_abs_gap_paper_vs_table2"] = max(abs(m["paper"]["accuracy_pct"] - m["reported_pct"]) for m in t2)
        out["swaps_strict_vs_code_l2"] = analysis.pairwise_swaps(
            [m["strict"]["accuracy_pct"] for m in t2], [m["code_l2"]["accuracy_pct"] for m in t2])
        out["pairs_table2"] = len(t2) * (len(t2) - 1) // 2
    return out


def main(out_dir=os.path.join(PKG, "results", "primary"), names=None):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if os.path.exists(out_dir):
        sys.exit(f"{out_dir} exists; refusing to overwrite (start a new run directory)")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    models = []
    for name in names or cohort.EVAL_COHORT:
        models.append(score_model(name))
        integrity.append_progress(progress, {"t": time.time(), "model": name})
    with integrity.open_new(os.path.join(out_dir, "scores.json")) as f:
        json.dump(models, f, indent=1)
    result = analyse(models)
    with integrity.open_new(os.path.join(out_dir, "analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
