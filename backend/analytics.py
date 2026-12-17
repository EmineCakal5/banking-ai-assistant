"""Aggregate-only queries. Access is enforced by the parent router."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException

from .db import database

# Interaction timestamps are stored in UTC, so report days are UTC days.
WINDOW = "DATE(i.created_at) BETWEEN :start AND :end"


def period(start: date | None = None, end: date | None = None):
    """Optional inclusive UTC date range. Omitting both keeps the all-time report."""
    if start and end and start > end:
        raise HTTPException(422, "Başlangıç tarihi bitiş tarihinden sonra olamaz.")
    return {"start": (start or date.min).isoformat(), "end": (end or date.max).isoformat()}


def reports(path):
    router = APIRouter()

    def counts(query, window):
        with database(path) as conn:
            return {key: count for key, count in conn.execute(query, window)}

    @router.get("/analytics/categories")
    def categories(window=Depends(period)):
        return counts(f"SELECT category,COUNT(*) FROM interactions i WHERE {WINDOW} "
                      "GROUP BY category", window)

    @router.get("/analytics/unanswered")
    def unanswered(window=Depends(period)):
        return counts(f"""SELECT status,COUNT(*) FROM interactions i
                         WHERE status!='answered' AND {WINDOW} GROUP BY status""", window)

    @router.get("/analytics/performance")
    def performance(window=Depends(period)):
        with database(path) as conn:
            return dict(conn.execute(f"""SELECT COUNT(*) AS samples,
                ROUND(AVG(response_ms),2) AS mean_ms, COUNT(generation_ms) AS model_calls,
                ROUND(AVG(generation_ms),2) AS mean_generation_ms FROM interactions i
                WHERE {WINDOW}""", window).fetchone())

    @router.get("/metrics")
    def metrics(window=Depends(period)):
        with database(path) as conn:
            conn.execute("BEGIN")
            row = dict(conn.execute(f"""SELECT COUNT(*) AS total,
                COUNT(CASE WHEN status='answered' THEN 1 END) AS answered,
                COUNT(CASE WHEN rating=1 THEN 1 END) AS positive,
                COUNT(CASE WHEN rating=-1 THEN 1 END) AS negative,
                ROUND(AVG(response_ms),2) AS mean_ms
                FROM interactions i LEFT JOIN feedback f ON i.id=f.interaction_id
                WHERE {WINDOW}""", window).fetchone())
            votes = row["positive"] + row["negative"]
            row["satisfaction"] = round(100 * row["positive"] / votes, 1) if votes else None
            row["unanswered"] = row["total"] - row["answered"]
            row["daily"] = dict(conn.execute(f"""SELECT DATE(i.created_at),COUNT(*)
                FROM interactions i WHERE {WINDOW}
                GROUP BY DATE(i.created_at) ORDER BY DATE(i.created_at)""", window))
            row["departments"] = dict(conn.execute(f"""SELECT department,COUNT(*)
                FROM interactions i JOIN users ON users.id=i.user_id
                WHERE {WINDOW} GROUP BY department""", window))
            row["documents"] = dict(conn.execute(f"""SELECT document_id,COUNT(*)
                FROM sources JOIN documents ON documents.id=sources.document_pk
                JOIN interactions i ON i.id=sources.interaction_id
                WHERE access_level='internal' AND {WINDOW} GROUP BY document_id""", window))
            return row

    return router
