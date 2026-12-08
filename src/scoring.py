"""Answer extraction and scoring rules for released MMLU-Pro predictions.

The three regexes are reimplemented from compute_accuracy.py in
https://github.com/TIGER-AI-Lab/MMLU-Pro at f418b116 (Apache-2.0).
"""
import json
import random
import re
import zipfile

LETTERS = "ABCDEFGHIJ"
SEED = 12345

FIRST = re.compile(r"answer is \(?([A-J])\)?")
SECOND = re.compile(r".*[aA]nswer:\s*([A-J])")
LAST_LETTER = re.compile(r"\b[A-J]\b(?!.*\b[A-J]\b)", re.DOTALL)

TEXT_FIELDS = ("model_outputs", "generated_text", "response", "rationale")


def response_text(row):
    for field in TEXT_FIELDS:
        if field in row:
            value = row[field]
            return value if isinstance(value, str) else ""
    raise KeyError("row has no response field")


def extract(text, rule):
    """Return (letter or None, stage) where stage names the pattern that matched."""
    m = FIRST.search(text)
    if m:
        return m.group(1), "first"
    if rule == "first_only":
        return None, "none"
    m = SECOND.search(text)
    if m:
        return m.group(1), "second"
    if rule in ("paper", "strict"):
        return None, "none"
    m = LAST_LETTER.search(text)
    if m:
        return m.group(0), "last_letter"
    return None, "none"


RULES = {
    # rule name: (extraction rule, fallback)
    "strict": ("strict", None),
    "paper": ("paper", "random10"),
    "code_l2": ("code_l2", "random10"),
    "code_l2_optcount": ("code_l2", "random_options"),
}


def score_rows(rows, rule_name, seed=SEED):
    """Score rows in file order. The random stream is reseeded per call so every model gets the same draws."""
    extraction, fallback = RULES[rule_name]
    rng = random.Random(seed)
    correct = 0
    stages = {"first": 0, "second": 0, "last_letter": 0, "none": 0}
    stage_correct = dict.fromkeys(stages, 0)
    per_row = []
    for row in rows:
        pred, stage = extract(response_text(row), extraction)
        stages[stage] += 1
        if pred is None and fallback == "random10":
            pred = rng.choice(LETTERS)
        elif pred is None and fallback == "random_options":
            pred = LETTERS[rng.randrange(max(1, len(row.get("options") or [])))]
        hit = pred == row["answer"]
        correct += hit
        stage_correct[stage] += hit
        per_row.append((row["question_id"], int(hit)))
    n = len(rows)
    return {
        "rule": rule_name, "n": n, "correct": correct,
        "accuracy_pct": round(100.0 * correct / n, 3) if n else None,
        "stage_counts": stages, "stage_correct": stage_correct,
    }, per_row


def load_zip(path):
    with zipfile.ZipFile(path) as zf:
        members = [m for m in zf.namelist() if m.endswith(".json") and not m.startswith("__MACOSX")]
        if len(members) != 1:
            raise ValueError(f"{path}: expected one JSON member, found {len(members)}")
        return json.loads(zf.read(members[0]))


def dedupe(rows):
    seen, out = set(), []
    for row in rows:
        if row["question_id"] not in seen:
            seen.add(row["question_id"])
            out.append(row)
    return out


def stored_pred_accuracy(rows):
    return round(100.0 * sum(r.get("pred") == r["answer"] for r in rows) / len(rows), 3)
