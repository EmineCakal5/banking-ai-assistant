"""Procedure library. Lists only the editions the API returns for this profile."""

from html import escape

import streamlit as st

from components.header import page_header
from components.icons import icon
from components.theme import page_width
from components.metric_card import metric_card, metric_row
from components.source_card import details_markup
from services import session
from services.api_client import ApiError
from utils.formatting import escape_markdown, format_date, format_number, paginate, split_steps
from utils.procedures import (ACCESS_LABELS, SORT_OPTIONS, filter_documents, parse_procedure,
                              question_about, sort_documents)

PAGE_SIZE = 12
FILTERS = ("library_query", "library_category", "library_access", "library_version")


def _first_page():
    st.session_state["library_page"] = 1


def _clear_filters():
    for key in FILTERS:
        st.session_state.pop(key, None)
    _first_page()


@st.dialog("Prosedür detayı", width="large", icon=":material/description:")
def _detail(doc):
    st.html(f'<div class="nb-detail-head"><span class="nb-doc-icon">{icon("document", 22)}</span>'
            f'<div><div class="nb-doc-code">{escape(doc["document_id"])} · v{doc["version"]}</div>'
            f'<h2>{escape(doc["title"])}</h2></div></div>')
    st.html(details_markup([
        ("Bölüm", doc["section"]), ("Kategori", doc["category"]), ("Sürüm", f"v{doc['version']}"),
        ("Yürürlük", format_date(doc["effective_date"])),
        ("Erişim", ACCESS_LABELS.get(doc["access_level"], doc["access_level"]))]))
    steps = split_steps(doc["text"])
    st.markdown("**Prosedür adımları**\n\n" + "\n".join(
        f"{number}. {escape_markdown(step)}" for number, step in enumerate(steps, 1)))
    st.caption("Adımlar kaynak metnin cümleleridir. Metin değiştirilmeden gösterilir.")
    if st.button("Bu prosedür hakkında soru sor", type="primary", icon=":material/forum:",
                 key="ask_about_document"):
        session.ask_later(question_about(doc))
        st.switch_page(session.page("assistant"))


@st.dialog("Yeni sürüm yayımla", icon=":material/upload_file:")
def _publish():
    st.caption("Yalnızca kurgusal ve gözden geçirilmiş bir Markdown prosedürü yükleyin. "
               "Dosya data/documents biçiminde olmalı ve sürüm numarası artmalıdır.")
    upload = st.file_uploader("Prosedür dosyası", type=["md"], key="publish_file")
    if st.button("Yayımla", type="primary", icon=":material/publish:", disabled=upload is None,
                 key="publish_submit"):
        try:
            doc = parse_procedure(upload.getvalue())
            session.api("/documents", "POST", doc)
        except ValueError:
            st.error("Geçersiz belge biçimi.")
            return
        except ApiError as error:
            st.error(error.message)
            return
        session.refresh_documents()
        session.new_chat()  # Earlier answers may cite the superseded edition.
        st.session_state["library_notice"] = (f"{doc['document_id']} v{doc['version']} "
                                              "yayımlandı. Sohbet geçmişi temizlendi.")
        st.rerun()


def _summary(docs):
    latest = max(docs, key=lambda doc: doc["effective_date"])
    metric_row([
        metric_card("Aktif prosedür", format_number(len(docs)), "document",
                    note="Yetkili olduğunuz yürürlükteki sürümler"),
        metric_card("Kategori", format_number(len({d["category"] for d in docs})), "folder",
                    tone="secondary", note="Veritabanındaki gerçek kategoriler"),
        metric_card("Son yürürlük", format_date(latest["effective_date"]), "calendar",
                    tone="secondary", note=f"{latest['document_id']} · {latest['title']}"),
    ], "Prosedür özeti")


def _filters(docs):
    categories = sorted({doc["category"] for doc in docs})
    levels = [level for level in ACCESS_LABELS if any(d["access_level"] == level for d in docs)]
    versions = sorted({doc["version"] for doc in docs})
    with st.container(key="card_filters", border=True):
        query_col, category_col, access_col, version_col, sort_col = st.columns(
            [3, 2, 2, 1.4, 2.2], vertical_alignment="bottom")
        query = query_col.text_input("Ara", placeholder="Doküman adı veya numarası",
                                     icon=":material/search:", key="library_query",
                                     on_change=_first_page)
        category = category_col.selectbox(
            "Kategori", [None, *categories], key="library_category", on_change=_first_page,
            format_func=lambda value: "Tüm kategoriler" if value is None else value)
        access = access_col.selectbox(
            "Erişim", [None, *levels], key="library_access", on_change=_first_page,
            format_func=lambda value: "Tümü" if value is None else ACCESS_LABELS[value])
        version = version_col.selectbox(
            "Sürüm", [None, *versions], key="library_version", on_change=_first_page,
            format_func=lambda value: "Tümü" if value is None else f"v{value}")
        order = sort_col.selectbox("Sıralama", SORT_OPTIONS, key="library_sort")
    return sort_documents(filter_documents(docs, query, category, access, version), order)


def _card(doc):
    with st.container(border=True, key=f"card_doc_{doc['document_id']}"):
        st.html(f'<div class="nb-doc-head"><span class="nb-doc-icon">{icon("document")}</span>'
                f'<div><div class="nb-doc-code">{escape(doc["document_id"])} · v{doc["version"]}</div>'
                f'<h3>{escape(doc["title"])}</h3></div></div>'
                f'<p class="nb-doc-section">{escape(doc["section"])} · Yürürlük '
                f'{escape(format_date(doc["effective_date"]))}</p>')
        with st.container(horizontal=True, vertical_alignment="center", gap="small"):
            st.badge(doc["category"], color="gray")
            restricted = doc["access_level"] != "internal"
            st.badge(ACCESS_LABELS.get(doc["access_level"], doc["access_level"]),
                     icon=":material/lock:" if restricted else ":material/groups:",
                     color="orange" if restricted else "blue")
            st.space("stretch")
            if st.button("İncele", key=f"open_{doc['document_id']}", icon=":material/visibility:"):
                return doc
    return None


def _pager(page, pages, total):
    with st.container(horizontal=True, horizontal_alignment="center", vertical_alignment="center",
                      key="library_pager"):
        if st.button("Önceki", icon=":material/chevron_left:", disabled=page <= 1,
                     key="library_previous"):
            st.session_state["library_page"] = page - 1
            st.rerun()
        st.html(f'<span class="nb-pager">Sayfa {page} / {pages} · {format_number(total)} prosedür</span>',
                width="content")
        if st.button("Sonraki", icon=":material/chevron_right:", icon_position="right",
                     disabled=page >= pages, key="library_next"):
            st.session_state["library_page"] = page + 1
            st.rerun()


def render():
    st.set_page_config(layout="wide")
    page_width(1360)
    user = session.current()
    docs = session.documents()
    with st.container(horizontal=True, vertical_alignment="bottom", key="library_top"):
        page_header("Prosedür Kütüphanesi", "Güncel banka prosedürlerini arayın ve inceleyin.",
                    eyebrow="Bilgi tabanı")
        if user.can_publish and st.button("Yeni sürüm yayımla", icon=":material/upload_file:",
                                          key="open_publish"):
            _publish()
    notice = st.session_state.pop("library_notice", None)
    if notice:
        st.success(escape_markdown(notice), icon=":material/check_circle:")
    if not docs:
        st.info("Profiliniz için erişilebilir prosedür bulunmuyor.")
        return

    _summary(docs)
    results = _filters(docs)
    items, page, pages = paginate(results, st.session_state.get("library_page", 1), PAGE_SIZE)
    if not results:
        st.html(f'<div class="nb-empty">{icon("search", 28)}<strong>Eşleşen prosedür yok</strong>'
                '<p>Arama ifadesini kısaltın veya filtreleri temizleyin.</p></div>')
        st.button("Filtreleri temizle", on_click=_clear_filters, key="library_reset",
                  icon=":material/filter_alt_off:")
        return
    st.html(f'<div class="nb-result-count">{format_number(len(results))} prosedür '
            f'gösteriliyor</div>')

    selected = None
    for start in range(0, len(items), 3):
        for column, doc in zip(st.columns(3, gap="medium"), items[start:start + 3]):
            with column:
                selected = _card(doc) or selected
    if pages > 1:
        _pager(page, pages, len(results))

    requested = st.query_params.get("belge")
    if requested:
        del st.query_params["belge"]
        selected = selected or next((d for d in docs if d["document_id"] == requested), None)
        if selected is None:
            st.toast("Prosedür bulunamadı veya erişim yetkiniz yok.", icon=":material/info:")
    if selected:
        _detail(selected)
