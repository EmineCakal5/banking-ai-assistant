"""RV-06: every model failure has an explicit, redacted outcome in demo and strict mode.

Failures are produced with real files in a temporary model folder, so the ONNX provider's
own exceptions are exercised. The repository's model files are never modified.
"""

import json
import shutil

import pytest
from fastapi.testclient import TestClient

from backend import models
from backend.main import create_app, local_keys
from backend.retrieval import respond
from scripts.evaluate import evaluate, verdict

ROW = dict(id=1, document_id="NB-101", title="Kayıp kart bildirimi", text="Görüşme ekranı.",
           keywords="kayıp kart")
OTHER = dict(ROW, id=2, document_id="NB-103", title="Kart teslimat takibi", keywords="kart teslim")
QUESTION = "Kayıp kart teslimatı"


def missing(folder):
    (folder / "e5" / "model_int8.onnx").unlink()


def corrupt(folder):
    (folder / "e5" / "model_int8.onnx").write_bytes(b"not a model")


def bad_tokenizer(folder):
    """Needs a loadable model so the failure happens at the tokenizer, not the session."""
    real = models.ROOT / ".runtime" / "models" / "e5" / "model_int8.onnx"
    if not real.is_file():
        pytest.skip("E5 model file not downloaded")
    shutil.copyfile(real, folder / "e5" / "model_int8.onnx")  # A copy: never damage the original.
    (folder / "e5" / "tokenizer.json").write_text("{", encoding="utf-8")


def fake_files(folder):
    for name in ("e5", "smol"):
        (folder / name).mkdir(parents=True)
        (folder / name / "tokenizer.json").write_text(json.dumps({"model": {"vocab": []}}))
        (folder / name / "model_int8.onnx").write_bytes(b"\0")


@pytest.fixture
def model_dir(tmp_path, monkeypatch):
    """Placeholder model files in a temporary folder. Tests damage them further as needed."""
    folder = tmp_path / "models"
    fake_files(folder)
    monkeypatch.setattr(models, "MODEL_DIR", folder)
    monkeypatch.setattr(models, "STATUS", {n: {"state": "not_loaded", "failures": 0, "last_error": None}
                                           for n in ("e5", "smol")})
    monkeypatch.setenv("NOVA_MODELS", "1")
    models.runtime.cache_clear()
    models.passage.cache_clear()
    yield folder
    models.runtime.cache_clear()
    models.passage.cache_clear()


@pytest.mark.parametrize("damage, reason", [(missing, "missing"), (corrupt, "malformed"),
                                            (bad_tokenizer, "malformed")])
def test_damaged_assets_fall_back_in_demo_mode(damage, reason, model_dir, monkeypatch):
    monkeypatch.delenv("NOVA_STRICT", raising=False)
    damage(model_dir)
    status, _, hits, _, mode = respond(QUESTION, [ROW, OTHER])
    assert (status, mode, len(hits)) == ("answered", "lexical-fallback", 2)
    assert models.STATUS["e5"]["state"] == reason and models.STATUS["e5"]["failures"] == 1


@pytest.mark.parametrize("damage, reason", [(missing, "missing"), (corrupt, "malformed")])
def test_damaged_assets_raise_a_typed_error_in_strict_mode(damage, reason, model_dir, monkeypatch):
    monkeypatch.setenv("NOVA_STRICT", "1")
    damage(model_dir)
    with pytest.raises(models.ModelUnavailable) as caught:
        respond(QUESTION, [ROW, OTHER])
    assert (caught.value.model, caught.value.reason) == ("e5", reason)
    assert str(model_dir) not in str(caught.value)


def test_runtime_failure_is_typed_without_the_provider_message(monkeypatch):
    class Session:
        def get_inputs(self):
            return []

        def run(self, *_):
            raise type("Fail", (Exception,), {})(r"[ONNXRuntimeError] C:\secret\path\model.onnx")

    monkeypatch.setattr(models, "STATUS", {n: {"state": "not_loaded", "failures": 0, "last_error": None}
                                           for n in ("e5", "smol")})
    monkeypatch.setattr(models, "runtime", lambda name: (Session(), {}))
    with pytest.raises(models.ModelUnavailable) as caught:
        models.encode("query: test")
    assert caught.value.reason == "runtime" and caught.value.__cause__ is None
    assert models.STATUS["e5"] == {"state": "runtime", "failures": 1, "last_error": "Fail"}
    assert "secret" not in str(caught.value) + json.dumps(models.STATUS)


def failing_responder(question, rows):
    raise models.ModelUnavailable("smol", "runtime", "Fail")


def test_strict_api_returns_503_and_stores_nothing(tmp_path):
    app = create_app(tmp_path, responder=failing_responder)
    client = TestClient(app)
    key = local_keys(tmp_path)["service"]
    response = client.post("/ask", json={"question": "Kartımı kaybettim"}, headers={"X-API-Key": key})
    assert response.status_code == 503
    assert response.json() == {"detail": "Model şu anda kullanılamıyor.", "model": "smol",
                               "reason": "runtime"}
    reviewer = local_keys(tmp_path)["reviewer"]
    assert client.get("/metrics", headers={"X-API-Key": reviewer}).json()["total"] == 0


def test_health_separates_database_and_models(tmp_path, model_dir, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    monkeypatch.delenv("NOVA_RETRIEVAL", raising=False)
    missing(model_dir)
    client = TestClient(create_app(tmp_path / "state"))
    body = client.get("/health").json()
    assert body["status"] == "ok" and body["database"] == "ready"
    assert body["models"]["enabled"] is False and body["models"]["e5"]["state"] == "missing"
    text = json.dumps(body)
    assert not any(secret in text for secret in [str(model_dir), str(tmp_path), "onnx",
                                                 *local_keys(tmp_path / "state").values()])
    (tmp_path / "state" / "nova.db").unlink()
    broken = client.get("/health")
    assert broken.status_code == 503 and broken.json()["database"] == "unavailable"


def one_fallback(question, rows):
    status, message, hits, elapsed, mode = respond(question, rows)
    if question == "Kayıp kart için hangi form?":
        mode = "e5+smol-fallback"
    elif hits:
        mode = "e5+smol"
    return status, message, hits, elapsed, mode


def test_strict_evaluation_names_the_case_with_one_fallback(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVA_MODELS", "0")
    rows = evaluate(tmp_path, responder=one_fallback)
    assert [r["id"] for r in rows if "-fallback" in r["mode"]] == ["EV-002"]
    assert verdict("models", rows) == "unexpected model fallback or error in: ['EV-002']"
    assert verdict("lexical", rows) is None
