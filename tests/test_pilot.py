import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from backend.db import ROOT, database
from backend.ingest import load
from backend.main import create_app, local_keys
from backend.retrieval import respond, words
from scripts.evaluate import evaluate
from scripts.trials import summarize


@pytest.fixture
def api(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    with TestClient(create_app(tmp_path)) as client:
        keys = local_keys(tmp_path)

        def request(method, url, user="service", **kw):
            return client.request(method, url, headers={"X-API-Key": keys[user]}, **kw)

        yield request


def test_openapi_and_invalid_identity(tmp_path):
    c = TestClient(create_app(tmp_path))
    assert c.get("/health").json()["status"] == "ok"
    assert c.get("/docs").status_code == 200
    assert sum(len(verbs) for verbs in c.get("/openapi.json").json()["paths"].values()) == 10
    assert c.get("/documents").status_code == 401
    assert c.post("/ask", headers={"X-API-Key": "invalid"},
                  json={"question": "kayıp kart"}).status_code == 401


def test_turkish_input_and_metadata():
    assert words("ŞİFREM, ÇALIŞIYOR") == ["sifrem", "calisiyor"]
    docs = load()
    assert 10 <= len({doc.document_id for doc in docs}) == len(docs) <= 15


@pytest.mark.parametrize("route", ["/metrics", "/analytics/categories",
                                   "/analytics/performance", "/analytics/unanswered"])
def test_review_routes(api, route):
    assert api("GET", route).status_code == 403
    assert api("GET", route, "reviewer").status_code == 200


def test_department_access(api):
    question = {"question": "Günlük mutabakat nerede?"}
    denied = api("POST", "/ask", json=question)
    assert denied.json()["status"] == "unanswered"
    assert "NB-112" not in denied.text and "NovaKontrol" not in denied.text
    assert "NB-112" not in api("GET", "/documents").text
    assert api("GET", "/documents/NB-112").status_code == 404
    assert api("GET", "/documents/NB-112", "operations").status_code == 200
    allowed = api("POST", "/ask", "operations", json=question).json()
    assert allowed["sources"][0]["document_id"] == "NB-112"
    assert "NB-112" not in api("GET", "/metrics", "reviewer").text


@pytest.mark.parametrize("value", [" ", "ab", "0000 0000 0000", "test@example.invalid",
                                   "Şifrem 1234", "x"*501])
def test_rejection_never_echoes_or_saves(api, value):
    response = api("POST", "/ask", json={"question": value})
    assert response.status_code == 422
    assert response.json().keys() == {"detail"}
    assert api("GET", "/metrics", "reviewer").json()["total"] == 0


def test_feedback_and_metrics(api, tmp_path):
    raw = "Kayıp kart hakkında denemeXYZ"
    result = api("POST", "/ask", json={"question": raw}).json()
    api("POST", "/ask", json={"question": "Hava durumu nedir?"})
    url = "/feedback/" + result["interaction_id"]
    assert api("PUT", url, "operations", json={"rating": 1}).status_code == 404
    for invalid in [True, 0, 2, "1"]:
        assert api("PUT", url, json={"rating": invalid}).status_code == 422
    for value in [-1, 1]:
        assert api("PUT", url, json={"rating": value}).status_code == 200
    stats = api("GET", "/metrics", "reviewer").json()
    assert stats["total"] == 2 and stats["answered"] == stats["unanswered"] == 1
    assert stats["positive"] == 1 and stats["negative"] == 0 and stats["satisfaction"] == 100
    assert sum(stats["daily"].values()) == 2
    with database(tmp_path / "nova.db") as conn:
        assert raw not in "\n".join(conn.iterdump())
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO feedback(interaction_id, rating) VALUES('unknown',1)")


def test_report_period(api, tmp_path):
    """Optional UTC date range on report routes. Omitting it keeps the all-time totals."""
    answered = api("POST", "/ask", json={"question": "Kayıp kart"}).json()
    api("POST", "/ask", json={"question": "Hava durumu nedir?"})
    api("PUT", f"/feedback/{answered['interaction_id']}", json={"rating": 1})
    with database(tmp_path / "nova.db") as conn:
        conn.execute("UPDATE interactions SET created_at='2026-01-05 09:00:00' WHERE id=?",
                     (answered["interaction_id"],))

    def report(route, **params):
        return api("GET", route, "reviewer", params=params)

    january = report("/metrics", start="2026-01-01", end="2026-01-31").json()
    assert january["total"] == january["answered"] == january["positive"] == 1
    assert january["daily"] == {"2026-01-05": 1} and january["documents"] == {"NB-101": 1}
    later = report("/metrics", start="2026-02-01").json()
    assert later["total"] == later["unanswered"] == 1 and later["satisfaction"] is None
    assert later["documents"] == {} and later["departments"] == {"Müşteri Hizmetleri": 1}
    assert report("/analytics/categories", end="2026-01-31").json() == {"Kart": 1}
    assert report("/analytics/unanswered", start="2026-02-01").json() == {"unanswered": 1}
    assert report("/analytics/performance", end="2026-01-31").json()["samples"] == 1
    assert report("/metrics").json()["total"] == 2
    assert report("/metrics", start="2026-02-01", end="2026-01-01").status_code == 422
    assert report("/metrics", start="17.12.2026").status_code == 422
    assert api("GET", "/metrics", params={"start": "2026-01-01"}).status_code == 403


def test_version_integrity(api, tmp_path):
    original = api("GET", "/documents/NB-101").json()
    question = {"question": "Kayıp kart"}
    first = api("POST", "/ask", json=question).json()
    revised = dict(original, version=2, text="Yeni örnek talimatı inceleyin.")
    assert api("POST", "/documents", json=revised).status_code == 403
    assert api("POST", "/documents", "publisher", json=revised).status_code == 201
    assert api("POST", "/documents", "publisher", json=revised).status_code == 409
    future = dict(revised, version=3, effective_date="2999-01-01")
    assert api("POST", "/documents", "publisher", json=future).status_code == 422
    assert api("POST", "/ask", json=question).json()["answer"] == revised["text"]
    with database(tmp_path / "nova.db") as db:
        assert db.execute("""SELECT version FROM documents JOIN sources
            ON documents.id=sources.document_pk WHERE interaction_id=?""",
            (first["interaction_id"],)).fetchone()[0] == 1


def test_corpus_regression(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    rows = evaluate(tmp_path)
    assert all(r["passed"] for r in rows)


def test_fallback(monkeypatch):
    from backend import models
    monkeypatch.setenv("NOVA_MODELS", "1")

    def missing(*_):
        raise models.ModelUnavailable("e5", "missing")

    monkeypatch.setattr(models, "rerank", missing)
    row = dict(id=1, document_id="NB-101", keywords="kayıp kart")
    result = respond("Kayıp kart", [row])
    assert result[0] == "answered" and result[-1] == "lexical-fallback"


def test_incomplete_trials():
    trial = dict(participant="A", department="Test", variant="loss", edition="v1",
                 mode="manual", seconds="12", outcome="timeout")
    sample = summarize([trial])[0]
    assert sample["manual"]["completion"] == 0
    assert sample["manual"]["mean_seconds"] is None
    assert sample["reduction_percent"] is None
    with pytest.raises(ValueError):
        summarize([trial, trial])


def test_two_correct_trials():
    trial = dict(participant="A", department="Test", variant="theft", edition="v1",
                 mode="manual", seconds="240", outcome="correct")
    assisted = dict(trial, mode="assisted", seconds="30")
    assert summarize([trial, assisted])[0]["reduction_percent"] == 87.5


def test_collection_contracts(tmp_path):
    """Replay Postman requests through ASGI without requiring a Postman account."""
    collection = json.loads((ROOT / "postman/NovaBank.postman_collection.json")
                            .read_text(encoding="utf-8"))
    client = TestClient(create_app(tmp_path))
    keys = local_keys(tmp_path)
    interaction = ""
    for item in collection["item"]:
        req = item["request"]
        route = req["url"].removeprefix("{{baseUrl}}").replace("{{interaction}}", interaction)
        headers = {h["key"]: keys[h["value"].strip("{}")] for h in req["header"]
                   if h["key"] == "X-API-Key"}
        body = json.loads(req["body"]["raw"]) if "body" in req else None
        reply = client.request(req["method"], route, headers=headers, json=body)
        assertion = item["event"][0]["script"]["exec"][0]
        assert f"status({reply.status_code})" in assertion, item["name"]
        if item["name"] == "Ask":
            interaction = reply.json()["interaction_id"]
            assert reply.json()["sources"][0]["document_id"] == "NB-101"
