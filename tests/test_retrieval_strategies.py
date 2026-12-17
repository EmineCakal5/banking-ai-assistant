"""Decision rules of the semantic and hybrid strategies, without model files.

A fake similarity function stands in for E5, so these tests check the rules around the
model and the authorization boundary, not model quality. Model quality is measured by
scripts/compare.py on the frozen evaluation sets.
"""

import numpy as np
import pytest

from backend import models
from backend.ingest import load
from backend.retrieval import respond
from scripts.evaluate import DATA, evaluate

WALLET = "Cüzdanımı düşürdüm ve banka kartım da içindeydi."


def rows():
    result = []
    for doc in load():
        row = doc.model_dump(mode="json")
        result.append(row | {"id": doc.document_id, "keywords": "\n".join(doc.keywords)})
    return [r for r in result if r["access_level"] == "internal"]


def favour(**scores):
    def similarities(question, candidates):
        scored = [(d, scores.get(d["id"].replace("-", "_"), 0.5)) for d in candidates]
        return sorted(scored, key=lambda item: -item[1])
    return similarities


@pytest.mark.parametrize("strategy", ["semantic", "hybrid"])
def test_paraphrase_without_trigger_can_reach_the_loss_procedure(strategy, monkeypatch):
    monkeypatch.setenv("NOVA_RETRIEVAL", strategy)
    monkeypatch.setattr(models, "similarities", favour(NB_101=0.9))
    status, _, hits, _, mode = respond(WALLET, rows())
    assert (status, [pk for pk, _ in hits]) == ("answered", ["NB-101"])
    assert mode == ("semantic" if strategy == "semantic" else "hybrid+semantic")


@pytest.mark.parametrize("strategy", ["semantic", "hybrid"])
def test_flat_scores_abstain(strategy, monkeypatch):
    monkeypatch.setenv("NOVA_RETRIEVAL", strategy)
    monkeypatch.setattr(models, "similarities", favour(NB_101=0.51))
    assert respond(WALLET, rows())[:3] == ("unanswered", "Bu konuda doğrulanabilir bir prosedür bulamadım.", [])


@pytest.mark.parametrize("strategy", ["semantic", "hybrid"])
def test_uncertain_loss_or_theft_asks_instead_of_answering(strategy, monkeypatch):
    monkeypatch.setenv("NOVA_RETRIEVAL", strategy)
    monkeypatch.setattr(models, "similarities", favour(NB_101=0.9, NB_102=0.899))
    status, message, hits, _, _ = respond("Kartım kayıp mı yoksa çalındı mı emin değilim.", rows())
    assert (status, message, hits) == ("clarify", "Kayıp mı, çalıntı mı bildirildi?", [])


def test_hybrid_never_replaces_a_clarification(monkeypatch):
    monkeypatch.setenv("NOVA_RETRIEVAL", "hybrid")
    monkeypatch.setattr(models, "similarities", favour(NB_103=0.95))
    assert respond("Kart", rows())[0] == "clarify"


def test_hybrid_reorders_but_keeps_the_lexical_set(monkeypatch):
    question = "Kayıp kart bildirdim, yeni kartımın teslimatı gecikti"
    monkeypatch.setenv("NOVA_RETRIEVAL", "lexical")
    lexical = [pk for pk, _ in respond(question, rows())[2]]
    monkeypatch.setenv("NOVA_RETRIEVAL", "hybrid")
    monkeypatch.setattr(models, "similarities", favour(NB_103=0.9, NB_101=0.6))
    hybrid = [pk for pk, _ in respond(question, rows())[2]]
    assert lexical == ["NB-101", "NB-103"] and hybrid == ["NB-103", "NB-101"]


def test_model_failure_falls_back_to_the_lexical_result(monkeypatch):
    def broken(question, candidates):
        raise models.ModelUnavailable("e5", "missing")
    monkeypatch.setenv("NOVA_RETRIEVAL", "hybrid")
    monkeypatch.setattr(models, "similarities", broken)
    status, _, hits, _, mode = respond("Kartımı kaybettim", rows())
    assert (status, [pk for pk, _ in hits], mode) == ("answered", ["NB-101"], "hybrid-fallback")


def test_unknown_strategy_is_rejected(monkeypatch):
    monkeypatch.setenv("NOVA_RETRIEVAL", "vector")
    with pytest.raises(ValueError):
        respond("Kartımı kaybettim", rows())


@pytest.mark.parametrize("strategy", ["semantic", "hybrid"])
def test_retired_and_denied_editions_never_reach_the_encoder(strategy, tmp_path, monkeypatch):
    seen = []

    def encode(text):
        seen.append(text)
        vector = np.random.default_rng(abs(hash(text)) % 2**32).normal(size=8)
        return vector / np.linalg.norm(vector)

    monkeypatch.setenv("NOVA_MODELS", "0")
    monkeypatch.setenv("NOVA_RETRIEVAL", strategy)
    monkeypatch.setattr(models, "encode", encode)
    models.passage.cache_clear()
    try:  # Service role only. The evaluator also inserts a retired NB-101 edition.
        evaluate(tmp_path, DATA / "paraphrase.json", minimum=1)
    finally:
        models.passage.cache_clear()
    passages = [t for t in seen if t.startswith("passage: ")]
    assert passages and len(passages) + sum(t.startswith("query: ") for t in seen) == len(seen)
    assert not any(marker in t for t in passages
                   for marker in ("ESKİ EĞİTİM NOTU", "Operasyon mutabakatı", "NovaKontrol"))
