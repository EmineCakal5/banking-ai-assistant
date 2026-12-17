"""Aggregate-only queries. Access is enforced by the parent router."""

from fastapi import APIRouter

from .db import database


def reports(path):
    router = APIRouter()

    def counts(query):
        with database(path) as conn:
            return {key: count for key, count in conn.execute(query)}

    @router.get("/analytics/categories")
    def categories():
        return counts("SELECT category,COUNT(*) FROM interactions GROUP BY category")

    @router.get("/analytics/unanswered")
    def unanswered():
        return counts("""SELECT status,COUNT(*) FROM interactions
                         WHERE status!='answered' GROUP BY status""")

    @router.get("/analytics/performance")
    def performance():
        with database(path) as conn:
            return dict(conn.execute("""SELECT COUNT(*) AS samples,
                ROUND(AVG(response_ms),2) AS mean_ms, COUNT(generation_ms) AS model_calls,
                ROUND(AVG(generation_ms),2) AS mean_generation_ms FROM interactions""").fetchone())

    @router.get("/metrics")
    def metrics():
        with database(path) as conn:
            conn.execute("BEGIN")
            row = dict(conn.execute("""SELECT COUNT(*) AS total,
                COUNT(CASE WHEN status='answered' THEN 1 END) AS answered,
                COUNT(CASE WHEN rating=1 THEN 1 END) AS positive,
                COUNT(CASE WHEN rating=-1 THEN 1 END) AS negative,
                ROUND(AVG(response_ms),2) AS mean_ms
                FROM interactions i LEFT JOIN feedback f ON i.id=f.interaction_id""").fetchone())
            votes = row["positive"] + row["negative"]
            row["satisfaction"] = round(100 * row["positive"] / votes, 1) if votes else None
            row["unanswered"] = row["total"] - row["answered"]
            row["daily"] = dict(conn.execute("""SELECT DATE(created_at),COUNT(*)
                FROM interactions GROUP BY DATE(created_at) ORDER BY DATE(created_at)"""))
            row["departments"] = dict(conn.execute("""SELECT department,COUNT(*)
                FROM interactions JOIN users ON users.id=interactions.user_id GROUP BY department"""))
            row["documents"] = dict(conn.execute("""SELECT document_id,COUNT(*)
                FROM sources JOIN documents ON documents.id=sources.document_pk
                WHERE access_level='internal' GROUP BY document_id"""))
            return row

    return router
