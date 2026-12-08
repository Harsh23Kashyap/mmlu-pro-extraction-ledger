import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analysis  # noqa: E402
import cohort  # noqa: E402
import scoring  # noqa: E402


def row(text, answer="B", qid=1, options=10):
    return {"question_id": qid, "answer": answer, "model_outputs": text, "options": ["x"] * options}


def test_first_pattern_wins():
    assert scoring.extract("so the answer is (C). Answer: D", "paper") == ("C", "first")


def test_second_pattern_only_after_first_fails():
    assert scoring.extract("Answer: D", "paper") == ("D", "second")
    assert scoring.extract("Answer: D", "first_only") == (None, "none")


def test_last_letter_only_in_code_rule():
    text = "I think it is E then"
    assert scoring.extract(text, "paper") == (None, "none")
    assert scoring.extract(text, "code_l2") == ("E", "last_letter")


def test_strict_counts_unparsed_wrong():
    summary, _ = scoring.score_rows([row("no letters here", "A")] * 50, "strict")
    assert summary["correct"] == 0 and summary["stage_counts"]["none"] == 50


def test_random_fallback_is_seeded_and_repeatable():
    rows = [row("nothing", "A", qid=i) for i in range(200)]
    a, _ = scoring.score_rows(rows, "paper")
    b, _ = scoring.score_rows(rows, "paper")
    assert a == b and 0 < a["correct"] < 60


def test_optcount_fallback_stays_in_range():
    rows = [row("nothing", "A", qid=i, options=3) for i in range(100)]
    summary, _ = scoring.score_rows(rows, "code_l2_optcount")
    assert summary["correct"] > 15


def test_dedupe_keeps_first():
    rows = [row("a", qid=1), row("b", qid=1), row("c", qid=2)]
    assert [r["model_outputs"] for r in scoring.dedupe(rows)] == ["a", "c"]


def test_response_field_variants():
    assert scoring.response_text({"generated_text": "x"}) == "x"
    assert scoring.response_text({"response": None}) == ""


def test_cohort_split_disjoint_and_sized():
    assert not set(cohort.DEV_SLICE) & set(cohort.EVAL_COHORT)
    groups = [cohort.entry(n)[3] for n in cohort.EVAL_COHORT]
    assert groups.count("base") == 13 and groups.count("tuned") == 12


def test_rank_statistics():
    assert analysis.kendall_tau([1, 2, 3], [1, 2, 3]) == 1
    assert analysis.pairwise_swaps([1, 2, 3], [3, 2, 1]) == 3
    assert analysis.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1)


def test_verdict_rules():
    assert analysis.verdict(1.0, 0.01, 0.99, (0.5, 1.5)) == "supported"
    assert analysis.verdict(-1.0, 0.99, 0.01, (-1.5, -0.5)) == "reversed"
    assert analysis.verdict(0.0, 0.5, 0.5, (-0.3, 0.3)) == "tie"
    assert analysis.verdict(0.5, 0.1, 0.9, (-0.2, 1.2)) == "inconclusive"


def test_permutation_detects_separated_groups():
    p_gt, p_lt = analysis.permutation_p([5, 6, 7, 8], [1, 2, 3, 4], n_perm=2000)
    assert p_gt < 0.05 and p_lt > 0.5


def test_runner_refuses_existing_output(tmp_path, monkeypatch):
    import run_primary
    monkeypatch.setattr(run_primary.integrity, "check_seal", lambda pkg: [])
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_primary.main(out_dir=str(tmp_path))


def test_runner_refuses_broken_seal(tmp_path, monkeypatch):
    import run_primary
    monkeypatch.setattr(run_primary.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal check failed"):
        run_primary.main(out_dir=str(tmp_path / "new"))
