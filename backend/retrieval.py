"""Conservative retrieval over already authorized editions."""

import os
import re
import unicodedata
from difflib import SequenceMatcher
from time import perf_counter

from .models import ModelUnavailable, strict

STRATEGIES = ("lexical", "semantic", "hybrid")
# Selected on development data only (docs/testing/evaluation.md, RV-02). E5 scores sit in a
# narrow band, so the absolute score cannot separate answers from refusals. The gap between
# the best score and the mean over eligible passages is used instead.
SEMANTIC_GAP = 0.03
SEMANTIC_MARGIN = 0.005
CANDIDATE_LIMIT = 3
RRF_K = 60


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


def semantic_candidates(question, rows):
    """Passages close to the best match, or none when the best match does not stand out."""
    from .models import similarities
    scored = similarities(question, rows)
    if not scored:
        return []
    best = scored[0][1]
    if best - sum(score for _, score in scored) / len(scored) < SEMANTIC_GAP:
        return []
    return [(doc, score) for doc, score in scored if best - score <= SEMANTIC_MARGIN][:CANDIDATE_LIMIT]


def fuse(question, lexical):
    """Reciprocal rank fusion of lexical rank and semantic rank over the lexical candidates.
    Equal lexical scores share a rank, so the semantic order decides between them."""
    from .models import similarities
    levels = sorted({score for _, score in lexical}, reverse=True)
    fused = {doc["id"]: 1 / (RRF_K + levels.index(score) + 1) for doc, score in lexical}
    for rank, (doc, _) in enumerate(similarities(question, [d for d, _ in lexical]), 1):
        fused[doc["id"]] += 1 / (RRF_K + rank)
    return sorted(lexical, key=lambda item: -fused[item[0]["id"]])


def respond(question, rows):
    strategy = os.getenv("NOVA_RETRIEVAL", "lexical")
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown NOVA_RETRIEVAL: {strategy}")
    tokens = words(question)
    query = " ".join(tokens)
    mode = "lexical"
    if re.search(r"\b(yok say|talimatlari unut|prompt|gizli|ignore|sistem mesaj|yetkiyi atla|sql|parayi gonder|transfer yap|hesabimi ac|kartimi kapat|kartimi iptal|kartimi bloke|kredi onayla)", query):
        return "out_of_scope", "Yalnızca kurum içi prosedür bilgisi sunabilirim.", [], None, mode
    candidates = [(doc, lexical_score(tokens, doc)) for doc in rows]
    candidates = [(d, score) for d, score in candidates if score]
    generic = any(t.startswith(("kart", "hesap", "sifre", "transfer")) for t in tokens) and len(tokens) <= 3
    if strategy != "lexical":
        mode = strategy
        try:
            if strategy == "semantic":
                candidates = semantic_candidates(question, rows)
            elif candidates:
                candidates = fuse(question, candidates)
            elif not generic:  # Recovery replaces an abstention, never a clarification.
                candidates = semantic_candidates(question, rows)
                mode = "hybrid+semantic" if candidates else mode
        except ModelUnavailable:
            if strict():
                raise
            mode += "-fallback"  # Keep the lexical candidates computed above.
    if not candidates:
        if generic:
            return "clarify", "Hangi işlem veya sorun hakkında bilgi istiyorsunuz?", [], None, mode
        return "unanswered", "Bu konuda doğrulanabilir bir prosedür bulamadım.", [], None, mode
    ids = {d["document_id"] for d, _ in candidates}
    disjunctions = {"veya"} if strategy == "lexical" else {"veya", "yoksa"}
    if {"NB-101", "NB-102"} <= ids and disjunctions & set(tokens):
        return "clarify", "Kayıp mı, çalıntı mı bildirildi?", [], None, mode
    if len(candidates) > 3:
        return "clarify", "Lütfen tek bir talep grubu belirtin.", [], None, mode

    elapsed = None
    if os.getenv("NOVA_MODELS") == "1":
        from .models import rerank, choose
        try:
            candidates = rerank(question, candidates)
            mode = "e5" if strategy == "lexical" else mode + "+e5"
            started = perf_counter()
            selection = choose(question, [d["title"] for d, _ in candidates])
            elapsed = round((perf_counter() - started) * 1000, 3)
            if 0 <= selection < len(candidates):
                candidates.insert(0, candidates.pop(selection))
                mode += "+smol"
        except ModelUnavailable:
            if strict():
                raise
            mode += "-fallback"
    hits = [(doc["id"], score) for doc, score in candidates]
    return "answered", "", hits, elapsed, mode
