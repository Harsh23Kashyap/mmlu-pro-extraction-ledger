"""Independent validator for results/primary-2 (written without importing the producer modules).

Re-derives every per-model count from the released zips using the extraction rules in PROTOCOL.md and the
public repo (compute_accuracy.py, evaluate_from_local.py), with linear-time equivalents of the two quadratic
patterns. Recomputes the primary endpoint and secondary measures, checks hashes, splits and identities, then
plants corruptions and confirms each is rejected. Writes results/primary-2-validation.json.
"""
import ast
import bisect
import copy
import hashlib
import itertools
import json
import os
import random
import re
import statistics
import sys
import zipfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results", "primary-2")
OUT = os.path.join(PKG, "results", "primary-2-validation.json")
EVAL_DIR = "../../cache/repos/MMLU-Pro/eval_results"
N_Q = 12032
LETTERS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]
SEED = 12345

R1 = re.compile(r"answer is \(?([A-J])\)?")
R2_ANY = re.compile(r"(?=[aA]nswer:\s*([A-J]))")  # every start, overlaps included
LAST = re.compile(r"\b[A-J]\b")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def regex2(text):
    """Same result as re.search(r'.*[aA]nswer:\\s*([A-J])', text): first line holding a match, last match on it."""
    hits = [(m.start(), m.group(1)) for m in R2_ANY.finditer(text)]
    if not hits:
        return None
    nl = [i for i, c in enumerate(text) if c == "\n"]
    line0 = bisect.bisect_left(nl, hits[0][0])
    pick = None
    for pos, letter in hits:
        if bisect.bisect_left(nl, pos) != line0:
            break
        pick = letter
    return pick


def last_letter(text):
    """Same result as re.search(r'\\b[A-J]\\b(?!.*\\b[A-J]\\b)', text, re.DOTALL): the last standalone letter."""
    last = None
    for m in LAST.finditer(text):
        last = m.group(0)
    return last


def cohort_table():
    """Read the frozen file-to-name table from src/cohort.py as data (ast literal), not as an import."""
    tree = ast.parse(open(os.path.join(PKG, "src", "cohort.py")).read())
    vals = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("TABLE2", "EXTRA", "DEV_SLICE"):
            vals[node.targets[0].id] = ast.literal_eval(node.value)
    rows = vals["TABLE2"] + vals["EXTRA"]
    return [r for r in rows if r[1] not in vals["DEV_SLICE"]]


def group_from_name(name):
    """PROTOCOL.md rule: Instruct, Chat, instruct suffixes and c4ai-command-r-v01 are tuned; the rest base."""
    return "tuned" if re.search(r"(?i)instruct|chat", name) or name == "c4ai-command-r-v01" else "base"


def n_options(opts):
    return len(opts) if isinstance(opts, list) else len(ast.literal_eval(opts))


def recompute_model(fname, reverse=False):
    path = os.path.join(EVAL_DIR, fname)
    with zipfile.ZipFile(path) as z:
        raw = json.loads(z.read(z.namelist()[0]))
    seen, rows = set(), []
    for r in raw:
        if r["question_id"] not in seen:
            seen.add(r["question_id"])
            rows.append(r)
    if reverse:
        rows.reverse()
    rec = {"file_sha256": sha256(path), "n_raw": len(raw), "n_unique": len(rows),
           "order_sha256": hashlib.sha256("\n".join(str(r["question_id"]) for r in rows).encode()).hexdigest()}
    if len(rows) != N_Q:
        rec["excluded"] = True
        return rec
    stages = []
    for r in rows:
        t = r["generated_text"]
        m = R1.search(t)
        if m:
            stages.append(("first", m.group(1)))
            continue
        p = regex2(t)
        if p is not None:
            stages.append(("second", p))
            continue
        p = last_letter(t)
        stages.append(("last_letter", p) if p is not None else ("none", None))
    for rule in ("strict", "paper", "code_l2", "code_l2_optcount"):
        rng = random.Random(SEED)
        cnt = dict.fromkeys(("first", "second", "last_letter", "none"), 0)
        cor = dict(cnt)
        for r, (st, p) in zip(rows, stages):
            if st == "last_letter" and rule in ("strict", "paper"):
                st, p = "none", None
            cnt[st] += 1
            if st == "none":
                if rule == "strict":
                    ok = False
                elif rule == "code_l2_optcount":
                    ok = rng.randint(0, n_options(r["options"]) - 1) == int(r["answer_index"])
                else:
                    ok = rng.choice(LETTERS) == r["answer"]
            else:
                ok = p == r["answer"]
            cor[st] += ok
        c = sum(cor.values())
        rec[rule] = {"n": len(rows), "correct": c, "accuracy_pct": round(100.0 * c / len(rows), 3),
                     "stage_counts": cnt, "stage_correct": cor}
    rec["rescue_pts"] = round(rec["code_l2"]["accuracy_pct"] - rec["strict"]["accuracy_pct"], 3)
    rec["unparsed_pct"] = round(100.0 * rec["strict"]["stage_counts"]["none"] / len(rows), 3)
    return rec


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


def kendall_b(a, b):
    c = d = ta = tb = 0
    for i, j in itertools.combinations(range(len(a)), 2):
        s = (a[i] - a[j]) * (b[i] - b[j])
        if s > 0:
            c += 1
        elif s < 0:
            d += 1
        else:
            ta += a[i] == a[j] and b[i] != b[j]
            tb += b[i] == b[j] and a[i] != a[j]
    return (c - d) / ((c + d + ta) * (c + d + tb)) ** 0.5


def exact_perm_p(base, tuned):
    pool = base + tuned
    nb, obs, tot = len(base), statistics.fmean(base) - statistics.fmean(tuned), sum(pool)
    n, nt = len(pool), len(pool) - len(base)
    ge = le = k = 0
    for comb in itertools.combinations(pool, nb):
        s = sum(comb)
        d = s / nb - (tot - s) / nt
        ge += d >= obs - 1e-12
        le += d <= obs + 1e-12
        k += 1
    return ge / k, le / k


def boot_ci(base, tuned, reps=10000):
    rng = random.Random(SEED)
    ds = sorted(statistics.fmean(rng.choices(base, k=len(base))) - statistics.fmean(rng.choices(tuned, k=len(tuned))) for _ in range(reps))
    return [ds[int(0.025 * reps)], ds[int(0.975 * reps) - 1]]


def verdict(diff, p_gt, p_lt, ci):
    if diff >= 0.8 and p_gt < 0.05:
        return "supported"
    if diff <= -0.8 and p_lt < 0.05:
        return "reversed"
    if -0.4 < ci[0] and ci[1] < 0.4:
        return "tie"
    return "inconclusive"


def check(scores, analysis, recomputed, table, stats_cache):
    """Return a list of {name, ok, detail}. stats_cache holds the expensive exact statistics keyed by inputs."""
    out = []
    add = lambda n, ok, d="": out.append({"name": n, "ok": bool(ok), "detail": d})
    names = [r[1] for r in table]
    add("cohort membership and order match the frozen table", [s["model"] for s in scores] == names,
        f"{len(scores)} records vs {len(names)} frozen")
    by = {s["model"]: s for s in scores}
    for fname, name, reported, group in table:
        s, r = by.get(name, {}), recomputed[name]
        add(f"{name}: file and sha256", s.get("file") == fname and s.get("file_sha256") == r["file_sha256"])
        add(f"{name}: group label from name rule", s.get("group") == group == group_from_name(name), s.get("group", ""))
        add(f"{name}: reported value", s.get("reported_pct") == reported)
        add(f"{name}: n_raw and n_unique", (s.get("n_raw"), s.get("n_unique")) == (r["n_raw"], r["n_unique"]))
        add(f"{name}: exclusion split", ("excluded" in s) == ("excluded" in r))
        if "excluded" in r:
            continue
        for rule in ("strict", "paper", "code_l2", "code_l2_optcount"):
            a, b = s.get(rule, {}), r[rule]
            same = all(a.get(k) == b[k] for k in ("n", "correct", "accuracy_pct", "stage_counts", "stage_correct"))
            ident = (sum(a.get("stage_counts", {}).values()) == a.get("n") and sum(a.get("stage_correct", {}).values()) == a.get("correct")
                     and abs(a.get("accuracy_pct", -1) - round(100.0 * a.get("correct", 0) / max(a.get("n", 1), 1), 3)) < 1e-9)
            add(f"{name}: {rule} counts recomputed", same and ident, json.dumps({"producer": a.get("correct"), "validator": b["correct"]}))
        add(f"{name}: first and second stages equal across rules",
            len({json.dumps([s[k]["stage_counts"]["first"], s[k]["stage_counts"]["second"]]) for k in ("strict", "paper", "code_l2", "code_l2_optcount")}) == 1)
        add(f"{name}: rescue_pts and unparsed_pct", s.get("rescue_pts") == r["rescue_pts"] and s.get("unparsed_pct") == r["unparsed_pct"])
    kept = [s for s in scores if "excluded" not in s]
    base = [s["rescue_pts"] for s in kept if s["group"] == "base"]
    tuned = [s["rescue_pts"] for s in kept if s["group"] == "tuned"]
    diff = statistics.fmean(base) - statistics.fmean(tuned)
    add("n_base and n_tuned", (analysis["n_base"], analysis["n_tuned"]) == (len(base), len(tuned)), f"{len(base)} base, {len(tuned)} tuned")
    add("excluded list", analysis["excluded"] == [s["model"] for s in scores if "excluded" in s])
    add("primary endpoint diff to 1e-9", abs(analysis["diff_base_minus_tuned"] - diff) < 1e-9, f"{diff:.6f}")
    add("group means", abs(analysis["mean_rescue_base"] - statistics.fmean(base)) < 1e-9 and abs(analysis["mean_rescue_tuned"] - statistics.fmean(tuned)) < 1e-9)
    key = json.dumps([base, tuned])
    if key not in stats_cache:
        stats_cache[key] = (exact_perm_p(base, tuned), boot_ci(base, tuned))
    (pg, pl), ci = stats_cache[key]
    add("permutation p within 0.003 of exact enumeration", abs(analysis["p_one_sided_greater"] - pg) < 0.003 and abs(analysis["p_one_sided_less"] - pl) < 0.003,
        f"exact p greater {pg:.5f}, p less {pl:.5f}")
    add("bootstrap interval within 0.1 points of independent bootstrap", all(abs(a - b) < 0.1 for a, b in zip(analysis["ci95"], ci)),
        f"independent [{ci[0]:.3f}, {ci[1]:.3f}]")
    add("verdict by the sealed rule", analysis["verdict"] == verdict(diff, pg, pl, analysis["ci95"]) == verdict(diff, pg, pl, ci), verdict(diff, pg, pl, ci))
    up = [s["unparsed_pct"] for s in kept]
    rs = [s["rescue_pts"] for s in kept]
    sp = pearson(ranks(up), ranks(rs))
    add("mechanism Spearman", abs(analysis["mechanism_spearman_unparsed_vs_rescue"] - sp) < 1e-9 and analysis["mechanism_pass"] == (sp >= 0.5), f"{sp:.4f}")
    add("mean unparsed by group", abs(analysis["mean_unparsed_base"] - statistics.fmean([s["unparsed_pct"] for s in kept if s["group"] == "base"])) < 1e-9
        and abs(analysis["mean_unparsed_tuned"] - statistics.fmean([s["unparsed_pct"] for s in kept if s["group"] == "tuned"])) < 1e-9)
    t2 = [s for s in kept if s["reported_pct"] is not None]
    pa, rep = [s["paper"]["accuracy_pct"] for s in t2], [s["reported_pct"] for s in t2]
    st, cl = [s["strict"]["accuracy_pct"] for s in t2], [s["code_l2"]["accuracy_pct"] for s in t2]
    swaps = sum((st[i] - st[j]) * (cl[i] - cl[j]) < 0 for i, j in itertools.combinations(range(len(t2)), 2))
    add("Table 2 count and pairs", analysis["table2_n"] == len(t2) and analysis["pairs_table2"] == len(t2) * (len(t2) - 1) // 2, f"{len(t2)} models")
    add("Kendall tau paper vs Table 2", abs(analysis["kendall_paper_vs_table2"] - kendall_b(pa, rep)) < 1e-9, f"{kendall_b(pa, rep):.4f}")
    add("max gap paper vs Table 2", abs(analysis["max_abs_gap_paper_vs_table2"] - max(abs(a - b) for a, b in zip(pa, rep))) < 1e-9)
    add("order swaps strict vs code_l2", analysis["swaps_strict_vs_code_l2"] == swaps, f"{swaps} of {len(t2) * (len(t2) - 1) // 2}")
    return out


def main():
    table = cohort_table()
    scores_p, analysis_p = os.path.join(RUN, "scores.json"), os.path.join(RUN, "analysis.json")
    scores, analysis = json.load(open(scores_p)), json.load(open(analysis_p))
    pinned = dict(line.rstrip("\n").split(None, 1)[::-1] for line in open(os.path.join(PKG, "environment", "inputs.sha256")) if line.strip())
    recomputed = {}
    for fname, name, _, _ in table:
        recomputed[name] = recompute_model(fname)
        print("validated", name, flush=True)
    stats_cache = {}
    checks = [{"name": f"{f}: sha256 matches environment/inputs.sha256", "ok": pinned.get(f) == recomputed[n]["file_sha256"], "detail": ""} for f, n, _, _ in table]
    checks += check(scores, analysis, recomputed, table, stats_cache)

    def rejected(sc, an, rc=recomputed):
        try:
            return not all(c["ok"] for c in check(sc, an, rc, table, stats_cache))
        except (KeyError, TypeError, ZeroDivisionError, statistics.StatisticsError):
            return True  # a malformed record cannot be validated, so it is rejected

    tests = []
    s = copy.deepcopy(scores); s[1], s[2] = s[2], s[1]
    tests.append({"name": "reorder two model records", "rejected": rejected(s, analysis)})
    rc = dict(recomputed); rc["Phi-3-mini-4k-instruct"] = recompute_model("model_outputs_Phi-3-mini-4k-instruct_5shots.zip", reverse=True)
    tests.append({"name": "reorder input rows of one file (reversed), recomputed", "rejected": rejected(scores, analysis, rc)})
    s = copy.deepcopy(scores); s[1]["code_l2"]["correct"] += 1
    tests.append({"name": "score change: one code_l2 correct count +1", "rejected": rejected(s, analysis)})
    a = copy.deepcopy(analysis); a["diff_base_minus_tuned"] += 0.01
    tests.append({"name": "score change: primary endpoint +0.01", "rejected": rejected(scores, a)})
    s = copy.deepcopy(scores); del s[5]
    tests.append({"name": "membership change: drop one model", "rejected": rejected(s, analysis)})
    s = copy.deepcopy(scores); s[0] = {k: v for k, v in s[0].items() if k != "excluded"}
    tests.append({"name": "membership change: un-exclude the 12,187-row file", "rejected": rejected(s, analysis)})
    s = copy.deepcopy(scores); s[1]["group"] = "base"
    tests.append({"name": "label flip: one tuned model to base", "rejected": rejected(s, analysis)})
    a = copy.deepcopy(analysis); a["verdict"] = "reversed"
    tests.append({"name": "label flip: verdict changed", "rejected": rejected(scores, a)})

    kept = [x for x in scores if "excluded" not in x]
    base = [x["rescue_pts"] for x in kept if x["group"] == "base"]
    tuned = [x["rescue_pts"] for x in kept if x["group"] == "tuned"]
    (pg, pl), ci = stats_cache[json.dumps([base, tuned])]
    rec = {"validator": "validate/validate_primary.py",
           "inputs": {"results/primary-2/scores.json": sha256(scores_p), "results/primary-2/analysis.json": sha256(analysis_p),
                      "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "n_checks": len(checks), "n_failed": sum(not c["ok"] for c in checks),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": statistics.fmean(base) - statistics.fmean(tuned), "n_base": len(base), "n_tuned": len(tuned),
                          "exact_permutation_p_greater": pg, "exact_permutation_p_less": pl, "independent_bootstrap_ci95": ci,
                          "per_model": {n: {"rescue_pts": r.get("rescue_pts"), "unparsed_pct": r.get("unparsed_pct")} for n, r in recomputed.items()}},
           "notes": ["Regex 2 and the last-letter rule are recomputed with linear-time equivalents; their equality with the repo patterns is checked on every row by the count comparison only, not row by row.",
                     "Table 2 reported values and the file-to-name table are read from src/cohort.py as literal data, not re-read from the paper PDF."]}
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; a validation record is never overwritten")
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("passed", "n_checks", "n_failed")}), [t for t in tests if not t["rejected"]])


if __name__ == "__main__":
    main()
