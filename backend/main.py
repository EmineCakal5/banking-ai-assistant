"""NovaBank local API. All application credentials stay on the demo host."""

import json
import os
import secrets
import sqlite3
import uuid
from pathlib import Path
from time import perf_counter

from fastapi import Depends, FastAPI, HTTPException, Response, Security
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader

from .db import ROOT, ROLES, database, eligible, initialize, publish
from .models import ModelUnavailable, readiness
from .schemas import Answer, Citation, Procedure, Question, Rating

AUTH = APIKeyHeader(name="X-API-Key", auto_error=False)


def local_keys(folder):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "keys.json"
    if not path.exists():
        with path.open("x", encoding="utf-8") as handle:
            json.dump({role: secrets.token_urlsafe(32) for role in ROLES}, handle, indent=2)
    keys = json.loads(path.read_text(encoding="utf-8"))
    if (keys.keys() != ROLES.keys() or len(set(keys.values())) != len(ROLES)
            or any(len(value) < 24 for value in keys.values())):
        raise ValueError("Invalid local credentials")
    return keys


def create_app(folder=None, documents=None, responder=None):
    folder = Path(folder or os.getenv("NOVA_HOME", ROOT / ".runtime"))
    keys = local_keys(folder)
    path = folder / "nova.db"
    if documents is None:
        from .ingest import load
        documents = load()
    if responder is None:
        from .retrieval import respond
        responder = respond
    initialize(path, documents)
    app = FastAPI(title="NovaBank Knowledge Assistant", version="1.0.0")

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request, exc):
        return JSONResponse({"detail": "Girdiyi kontrol edin. Kişisel veri kullanmayın."}, 422)

    @app.exception_handler(ModelUnavailable)
    async def model_unavailable(request, exc):
        # Strict mode only. Demo mode falls back before this point. No interaction is stored.
        return JSONResponse({"detail": "Model şu anda kullanılamıyor.", "model": exc.model,
                             "reason": exc.reason}, 503)

    def identity(key: str | None = Security(AUTH)):
        for user, expected in keys.items():
            if key and secrets.compare_digest(key.encode(), expected.encode()):
                return user
        raise HTTPException(401, "Geçersiz erişim anahtarı.")

    def reviewer(user=Depends(identity)):
        if user != "reviewer":
            raise HTTPException(403, "Yetki gerekli.")

    @app.get("/health")
    def health(response: Response):
        """Database readiness decides the status code. Models are optional and reported."""
        try:
            with database(path) as conn:
                found = conn.execute("SELECT 1 FROM documents WHERE active=1 LIMIT 1").fetchone()
            state = "ready" if found else "empty"
        except sqlite3.Error:
            state = "unavailable"
        if state != "ready":
            response.status_code = 503
        return {"status": "ok" if state == "ready" else "unavailable", "database": state,
                "models": readiness()}

    @app.get("/documents", response_model=list[Procedure])
    def documents_list(user=Depends(identity)):
        with database(path) as conn:
            return [public_document(row) for row in eligible(conn, user)]

    @app.get("/documents/{id}", response_model=Procedure)
    def get_document(id: str, user=Depends(identity)):
        with database(path) as conn:
            for row in eligible(conn, user):
                if row["document_id"] == id:
                    return public_document(row)
        raise HTTPException(404, "Kayıt bulunamadı.")

    @app.post("/documents", status_code=201)
    def add_document(document: Procedure, user=Depends(identity)):
        if user != "publisher":
            raise HTTPException(403, "Yayın yetkisi gerekli.")
        with database(path) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                publish(conn, document)
            except ValueError as exc:
                raise HTTPException(409, "Daha yüksek bir sürüm gerekli.") from exc
        return {"document_id": document.document_id, "version": document.version}

    @app.post("/ask", response_model=Answer)
    def ask(body: Question, user=Depends(identity)):
        start = perf_counter()
        with database(path) as conn:
            rows = eligible(conn, user)
            status, message, hits, elapsed, mode = responder(body.question, rows)
            conn.execute("BEGIN IMMEDIATE")
            current = {d["id"]: d for d in eligible(conn, user)}
            if any(pk not in current for pk, _ in hits):
                raise HTTPException(409, "Belge güncellendi. Tekrar deneyin.")
            citations = [Citation.model_validate(current[pk]) for pk, _ in hits]
            if citations:
                message = "\n\n".join(c.text for c in citations)
            interaction = uuid.uuid4().hex
            category = current[hits[0][0]]["category"] if hits else "Diğer"
            duration = round((perf_counter() - start) * 1000, 3)
            conn.execute("""INSERT INTO interactions
                (id,user_id,category,status,response_ms,generation_ms) VALUES(?,?,?,?,?,?)""",
                (interaction, user, category, status, duration, elapsed))
            conn.executemany("INSERT INTO sources VALUES(?,?,?)",
                             [(interaction, pk, score) for pk, score in hits])
            return Answer(interaction_id=interaction, status=status, answer=message,
                          sources=citations, response_ms=duration, generation_ms=elapsed, mode=mode)

    @app.put("/feedback/{id}")
    def feedback(id: str, data: Rating, user=Depends(identity)):
        with database(path) as conn:
            owner = conn.execute("SELECT 1 FROM interactions WHERE id=? AND user_id=?",
                                 (id, user)).fetchone()
            if not owner:
                raise HTTPException(404, "Kayıt bulunamadı.")
            conn.execute("""INSERT INTO feedback(interaction_id,rating) VALUES(?,?)
                ON CONFLICT(interaction_id) DO UPDATE SET rating=excluded.rating,
                updated_at=CURRENT_TIMESTAMP""", (id, data.rating))
        return data

    from .analytics import reports
    app.include_router(reports(path), dependencies=[Depends(reviewer)])
    return app


def public_document(row):
    fields = {k: row[k] for k in Procedure.model_fields}
    fields["keywords"] = fields["keywords"].splitlines()
    return Procedure.model_validate(fields)
