"""Procedure catalogue helpers shared by the assistant and library views."""

import json
import unicodedata

ACCESS_LABELS = {"internal": "Tüm çalışanlar", "operations": "Operasyon'a özel"}

# Each card targets one existing synthetic procedure. A card is shown only when the
# signed-in profile can read that procedure (see visible_suggestions). Every question
# is checked against the API in tests/test_frontend.py.
SUGGESTIONS = (
    {"title": "Kayıp Kart", "document_id": "NB-101", "icon": ":material/credit_card_off:",
     "question": "Kayıp kart bildiriminde hangi adımlar izlenmeli?"},
    {"title": "Hesap Açılışı", "document_id": "NB-104", "icon": ":material/account_balance:",
     "question": "Yeni hesap açmak için gerekli belgeler nelerdir?"},
    {"title": "Para Transferleri", "document_id": "NB-106", "icon": ":material/sync_alt:",
     "question": "Bekleyen EFT işlemi nasıl kontrol edilir?"},
    {"title": "Mobil Bankacılık", "document_id": "NB-105", "icon": ":material/smartphone:",
     "question": "Şifresini unutan müşteri nasıl yönlendirilir?"},
    {"title": "Kart Teslimatı", "document_id": "NB-103", "icon": ":material/local_shipping:",
     "question": "Teslim edilmeyen kartlar için ne yapılmalı?"},
    {"title": "Ödeme İtirazı", "document_id": "NB-107", "icon": ":material/receipt_long:",
     "question": "Mükerrer ödeme bildirimi nasıl oluşturulur?"},
)

SORT_OPTIONS = ("Doküman numarası", "Başlık (A–Z)", "Yürürlük tarihi (yeni → eski)",
                "Sürüm (yüksek → düşük)")


def visible_suggestions(documents):
    allowed = {doc["document_id"] for doc in documents}
    return [item for item in SUGGESTIONS if item["document_id"] in allowed]


def question_about(doc):
    """A question that the current retrieval resolves to exactly this procedure."""
    return f"{doc['title']} ({doc['section']}) için hangi adımlar izlenmeli?"


def fold(text):
    """Case and diacritic insensitive form, so 'kayip' finds 'Kayıp'."""
    text = unicodedata.normalize("NFKD", str(text).casefold().replace("ı", "i"))
    return "".join(char for char in text if not unicodedata.combining(char))


def filter_documents(documents, query="", category=None, access=None, version=None):
    needle = fold(query.strip())
    return [doc for doc in documents
            if (not needle or needle in fold(f"{doc['document_id']} {doc['title']}"))
            and (not category or doc["category"] == category)
            and (not access or doc["access_level"] == access)
            and (version is None or doc["version"] == version)]


def sort_documents(documents, order):
    if order == SORT_OPTIONS[1]:
        return sorted(documents, key=lambda doc: fold(doc["title"]))
    if order == SORT_OPTIONS[2]:
        return sorted(documents, key=lambda doc: (doc["effective_date"], doc["document_id"]),
                      reverse=True)
    if order == SORT_OPTIONS[3]:
        return sorted(documents, key=lambda doc: (-doc["version"], doc["document_id"]))
    return sorted(documents, key=lambda doc: doc["document_id"])


def parse_procedure(raw):
    """Parse an uploaded Markdown edition in the repository format (see data/documents)."""
    try:
        _, meta, content = raw.decode("utf-8-sig").split("---", 2)
        doc = json.loads(meta)
        section, passage = content.split("## ", 1)[1].split("\n", 1)
        if not isinstance(doc, dict) or section.strip() != doc["section"]:
            raise ValueError("Section mismatch")
        doc["text"] = passage.strip()
    except (ValueError, IndexError, KeyError, TypeError, UnicodeDecodeError) as exc:
        raise ValueError("Invalid procedure file") from exc
    return doc
