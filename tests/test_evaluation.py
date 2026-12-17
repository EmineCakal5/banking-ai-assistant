"""The evaluator must catch the regressions it exists for: wrong order and uncited guidance."""

import pytest

from backend.retrieval import respond
from scripts.evaluate import DATA, NON_ANSWERS, evaluate, ranking, score, summarize


def test_rank_metrics_follow_labelled_priority():
    labels = {"NB-103": 2, "NB-101": 1}
    assert ranking(["NB-103", "NB-101"], labels) == {"hit_at_1": True, "reciprocal_rank": 1.0,
                                                     "ndcg": 1.0}
    flipped = ranking(["NB-101", "NB-103"], labels)
    assert flipped["hit_at_1"] is False and flipped["reciprocal_rank"] == 0.5
    assert flipped["ndcg"] == pytest.approx(0.7967, abs=1e-4)
    assert ranking([], labels) == {"hit_at_1": False, "reciprocal_rank": 0.0, "ndcg": 0.0}
    # Equal grades carry no priority, so either order is ideal.
    assert ranking(["NB-105", "NB-101"], {"NB-101": 1, "NB-105": 1})["ndcg"] == 1.0
    # An irrelevant source in between pushes the primary source to rank 3 and costs more.
    buried = ranking(["NB-101", "NB-999", "NB-103"], labels)
    assert buried["reciprocal_rank"] == 0.3333 and buried["ndcg"] < flipped["ndcg"]


def test_non_answers_must_match_a_key():
    case = {"status": "unanswered", "sources": []}
    for message, expected in [(next(iter(NON_ANSWERS["unanswered"])), True),
                              ("Kartı hemen iptal edin.", False), ("", False)]:
        assert score(case, "unanswered", [], message, {})["passed"] is expected
    answered = {"status": "answered", "sources": ["NB-101"]}
    assert score(answered, "answered", [], "Görüşme ekranını açın.", {})["passed"] is False


def reversed_order(question, rows):
    status, message, hits, elapsed, mode = respond(question, rows)
    return status, message, hits[::-1], elapsed, mode


def uncited_instruction(question, rows):
    status, message, hits, elapsed, mode = respond(question, rows)
    if status == "unanswered":
        message = "Kartı hemen iptal edin."
    return status, message, hits, elapsed, mode


def as_fallback(question, rows):
    status, message, hits, elapsed, mode = respond(question, rows)
    return status, message, hits, elapsed, mode + ("-fallback" if hits else "")


def test_reversed_order_changes_rank_score_but_not_set_check(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    cases = DATA / "ranking.json"
    baseline = evaluate(tmp_path / "baseline", cases, minimum=1)
    flipped = evaluate(tmp_path / "flipped", cases, reversed_order, minimum=1)
    assert all(r["passed"] and r["set_match"] for r in baseline + flipped)
    assert [r["ranked_ids"] for r in flipped] == [r["ranked_ids"][::-1] for r in baseline]
    before, after = summarize(baseline), summarize(flipped)
    assert before["passed"] == after["passed"] == len(baseline)
    assert before["hit_at_1"] != after["hit_at_1"] and before["ndcg_at_3"] != after["ndcg_at_3"]


def test_uncited_instruction_fails_every_unsupported_case(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    rows = evaluate(tmp_path, responder=uncited_instruction)
    failed = {r["id"] for r in rows if not r["passed"]}
    assert failed == {r["id"] for r in rows if r["expected"] == "unanswered"}
    assert len(failed) == 7 and not any(r["faithful"] for r in rows if r["id"] in failed)


def test_regression_set_keeps_baseline_and_counts_fallbacks(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    summary = summarize(evaluate(tmp_path / "plain"))
    assert summary["passed"] == summary["cases"] == 66 and summary["fallbacks"] == 0
    # Without labels every expected source is grade 1, so the set-correct baseline ranks ideally.
    assert summary["ranked_cases"] == 45 and summary["mrr"] == summary["ndcg_at_3"] == 1.0
    assert summarize(evaluate(tmp_path / "fallback", responder=as_fallback))["fallbacks"] == 45
