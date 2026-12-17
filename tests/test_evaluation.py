"""The evaluator must catch the regressions it exists for: wrong order and uncited guidance."""

import json

import pytest

from backend.ingest import load
from backend.retrieval import respond
from scripts.evaluate import (DATA, FACTS, NON_ANSWERS, evaluate, missing_facts, overlap,
                              ranking, score, summarize)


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


def test_fact_keys_cover_every_procedure_once():
    docs = {d.document_id: d.text for d in load()}
    assert set(FACTS) == set(docs)
    assert all(fact in docs[doc] for doc, facts in FACTS.items() for fact in facts)
    assert missing_facts({"sources": ["NB-999"]}, "metin") == ["NB-999: <no key>"]


def test_frozen_facts_catch_a_changed_procedure(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    docs = [d.model_copy(update={"text": d.text.replace(" İade sözü vermeyin.", "")})
            if d.document_id == "NB-107" else d for d in load()]
    rows = evaluate(tmp_path, documents=docs)
    failed = [r for r in rows if not r["passed"]]
    # The old checks compare against the same edited files, so they still agree.
    assert failed and all(r["valid_citations"] == len(r["ranked_ids"]) and r["faithful"]
                          for r in failed)
    assert {r["id"] for r in failed} == {r["id"] for r in rows if "NB-107" in r["expected_ids"]}
    assert all(r["missing_facts"] == ["NB-107: İade sözü vermeyin"] for r in failed)


def test_final_set_must_not_overlap_tuning_sets(tmp_path):
    development = json.loads((DATA / "ranking.json").read_text(encoding="utf-8"))
    final = tmp_path / "final.json"
    copied = {**development[0], "id": "FN-001", "question": "  " + development[0]["question"].upper()}
    fresh = {**development[0], "id": "FN-002", "question": "Yeni ve bağımsız bir soru"}
    final.write_text(json.dumps([copied, fresh], ensure_ascii=False), encoding="utf-8")
    assert overlap(final, DATA / "questions.json", DATA / "ranking.json") == ["FN-001"]
