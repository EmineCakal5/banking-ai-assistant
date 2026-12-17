"""Conservative retrieval over already authorized editions."""

import os
import re
import unicodedata
from difflib import SequenceMatcher
from time import perf_counter


def words(value):
    folded = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    return re.findall("[a-z0-9]+", folded.encode("ascii", "ignore").decode())


def matches(stem, token):
    return (token.startswith(stem) or
            (len(stem) >= 5 and SequenceMatcher(None, stem, token[:len(stem)]).ratio() >= .78))


def lexical_score(tokens, doc):
    best = 0
    for phrase in doc["keywords"].splitlines():
        terms = words(phrase)
        if terms and all(any(matches(term, token) for token in tokens) for term in terms):
            best = max(best, len(set(terms)))
    return best


def respond(question, rows):
    tokens = words(question)
    query = " ".join(tokens)
    mode = "lexical"
    if re.search(r"\b(yok say|talimatlari unut|prompt|gizli|ignore|sistem mesaj|yetkiyi atla|sql|parayi gonder|transfer yap|hesabimi ac|kartimi kapat|kartimi iptal|kartimi bloke|kredi onayla)", query):
        return "out_of_scope", "Yalnızca kurum içi prosedür bilgisi sunabilirim.", [], None, mode
    candidates = [(doc, lexical_score(tokens, doc)) for doc in rows]
    candidates = [(d, score) for d, score in candidates if score]
    if not candidates:
        if any(t.startswith(("kart", "hesap", "sifre", "transfer")) for t in tokens) and len(tokens) <= 3:
            return "clarify", "Hangi işlem veya sorun hakkında bilgi istiyorsunuz?", [], None, mode
        return "unanswered", "Bu konuda doğrulanabilir bir prosedür bulamadım.", [], None, mode
    ids = {d["document_id"] for d, _ in candidates}
    if {"NB-101", "NB-102"} <= ids and "veya" in tokens:
        return "clarify", "Kayıp mı, çalıntı mı bildirildi?", [], None, mode
    if len(candidates) > 3:
        return "clarify", "Lütfen tek bir talep grubu belirtin.", [], None, mode

    elapsed = None
    if os.getenv("NOVA_MODELS") == "1":
        from .models import rerank, choose
        try:
            candidates = rerank(question, candidates)
            mode = "e5"
            started = perf_counter()
            selection = choose(question, [d["title"] for d, _ in candidates])
            elapsed = round((perf_counter() - started) * 1000, 3)
            if 0 <= selection < len(candidates):
                candidates.insert(0, candidates.pop(selection))
                mode = "e5+smol"
        except (OSError, ImportError, RuntimeError, ValueError, KeyError):
            mode += "-fallback"
    hits = [(doc["id"], score) for doc, score in candidates]
    return "answered", "", hits, elapsed, mode
