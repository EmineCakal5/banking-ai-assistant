"""Expandable citation card. Shows only the permitted passage returned by the API."""

from html import escape

import streamlit as st

from services import session
from utils.formatting import format_date
from utils.procedures import ACCESS_LABELS


def details_markup(rows):
    items = "".join(f"<div><dt>{escape(label)}</dt><dd>{escape(str(value))}</dd></div>"
                    for label, value in rows)
    return f'<dl class="nb-details">{items}</dl>'


def source_card(source, meta, key):
    label = f"{source['document_id']} · {source['title']} · v{source['version']}"
    with st.expander(label, icon=":material/description:", key=f"source_{key}"):
        rows = [("Doküman no", source["document_id"]), ("Sürüm", f"v{source['version']}"),
                ("Bölüm", source["section"])]
        notice = ""
        if meta:
            rows += [("Kategori", meta["category"]),
                     ("Yürürlük", format_date(meta["effective_date"])),
                     ("Erişim", ACCESS_LABELS.get(meta["access_level"], meta["access_level"]))]
            if meta["version"] != source["version"]:
                notice = (f'<p class="nb-note nb-note-warning">Bu yanıttan sonra v{meta["version"]} '
                          "yayımlandı. Güncel metni kütüphaneden inceleyin.</p>")
        st.html(details_markup(rows) + notice +
                f'<blockquote class="nb-quote">{escape(source["text"])}</blockquote>'
                '<p class="nb-caption">Metin, yetkili olduğunuz sürümden değiştirilmeden alınmıştır.</p>')
        if meta:
            st.page_link(session.page("documents"), label="Prosedür kütüphanesinde aç",
                         icon=":material/open_in_new:", query_params={"belge": source["document_id"]})
