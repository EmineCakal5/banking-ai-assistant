"""Conversation turns: a right-aligned question and a sourced assistant reply."""

import re
from html import escape

import streamlit as st

from components.icons import icon
from components.source_card import source_card
from components.theme import LOGO
from services import session
from services.api_client import ApiError
from utils.formatting import escape_markdown, format_duration, split_steps

AVATAR = str(LOGO)
MODES = {"lexical": "Sözcük araması", "e5": "Anlamsal sıralama (E5)",
         "e5+smol": "Yerel model (E5 + SmolLM2)"}
STATUS = {
    "clarify": (":material/help:", "Netleştirme gerekiyor",
                "İşlem türünü veya müşterinin bildirdiği durumu belirterek yeniden sorun."),
    "unanswered": (":material/search_off:", "Doğrulanabilir kaynak bulunamadı",
                   "Soruyu farklı ifade edin veya Prosedür Kütüphanesi'nde arayın."),
    "out_of_scope": (":material/block:", "Kapsam dışı talep",
                     "Asistan yalnızca bilgi verir. İşlem yapamaz ve kayıt değiştiremez."),
}
FEEDBACK = {1: ":material/thumb_up: Faydalı", -1: ":material/thumb_down: Faydalı değil"}
_SAFE_ID = re.compile(r"[0-9a-f]{8,64}")


def mode_label(mode):
    if mode in MODES:
        return MODES[mode]
    if mode.endswith("-fallback"):
        return "Model kullanılamadı, sözcük aramasına dönüldü"
    return "Yedek arama"


def user_message(text, key):
    with st.container(horizontal=True, horizontal_alignment="right", key=f"user_row_{key}"):
        with st.container(key=f"user_msg_{key}", width="content"):
            st.markdown(escape_markdown(text))


def answer_markdown(sources):
    """Numbered steps per cited section. Sentences are shown verbatim, only split."""
    blocks = []
    for source in sources:
        lines = [f"**{escape_markdown(source['title'])}** · {escape_markdown(source['section'])}", ""]
        lines += [f"{number}. {escape_markdown(step)}"
                  for number, step in enumerate(split_steps(source["text"]), 1)]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def copy_text(sources):
    parts = []
    for source in sources:
        steps = [f"{n}. {step}" for n, step in enumerate(split_steps(source["text"]), 1)]
        parts.append("\n".join([source["title"], *steps,
                                f"Kaynak: {source['document_id']} · v{source['version']} · "
                                f"{source['section']}"]))
    return "\n\n".join(parts)


def copy_button(text, element_id):
    """Clipboard button. The text travels in an escaped data attribute, never inside the script."""
    st.html(
        f'<button type="button" class="nb-copy" id="{element_id}" data-text="{escape(text, quote=True)}" '
        f'aria-label="Yanıtı panoya kopyala">{icon("copy", 16, "muted-strong")}'
        '<span>Kopyala</span></button>'
        f'<script>(() => {{ const b = document.getElementById("{element_id}");'
        ' if (!b || b.dataset.bound) return; b.dataset.bound = "1";'
        ' const label = b.querySelector("span");'
        ' const done = (text) => { label.textContent = text; setTimeout(() => label.textContent = "Kopyala", 2000); };'
        ' b.addEventListener("click", async () => { const value = b.dataset.text;'
        ' try { await navigator.clipboard.writeText(value); done("Kopyalandı"); }'
        ' catch (error) { const area = document.createElement("textarea"); area.value = value;'
        ' document.body.appendChild(area); area.select();'
        ' done(document.execCommand("copy") ? "Kopyalandı" : "Kopyalanamadı"); area.remove(); } });'
        ' })();</script>',
        width="content", unsafe_allow_javascript=True)


def _rate(turn, widget):
    value = st.session_state[widget]
    if value is None:  # The API keeps one vote per answer; a vote can change but not be withdrawn.
        st.session_state[widget] = turn["rating"]
        return
    try:
        session.api(f"/feedback/{turn['result']['interaction_id']}", "PUT", {"rating": value})
    except ApiError as error:
        st.session_state[widget] = turn["rating"]
        st.toast(error.message, icon=":material/error:")
        return
    turn["rating"] = value
    st.toast("Geri bildiriminiz kaydedildi.", icon=":material/check_circle:")


@st.fragment
def _actions(turn, key):
    sources = turn["result"]["sources"]
    with st.container(horizontal=True, vertical_alignment="center", gap="small",
                      key=f"actions_{key}"):
        if sources and _SAFE_ID.fullmatch(key):
            copy_button(copy_text(sources), f"copy-{key}")
        widget = f"feedback_{key}"
        st.segmented_control("Bu yanıt faydalı mıydı?", list(FEEDBACK), format_func=FEEDBACK.get,
                             default=turn["rating"], key=widget, label_visibility="collapsed",
                             on_change=_rate, args=(turn, widget))


def assistant_message(turn, key, documents):
    result = turn["result"]
    sources = result["sources"]
    with st.chat_message("assistant", avatar=AVATAR):
        if result["status"] == "answered" and sources:
            st.markdown(answer_markdown(sources))
        else:
            icon, title, hint = STATUS.get(result["status"], STATUS["unanswered"])
            st.markdown(f"{icon} **{title}**  \n{escape_markdown(result['answer'])}")
            st.caption(hint)
        if sources:
            st.html('<div class="nb-sources-label">Kullanılan kaynaklar</div>')
            for index, source in enumerate(sources):
                source_card(source, documents.get(source["document_id"]), f"{key}_{index}")
        meta = [f"Yanıt süresi {format_duration(result['response_ms'])}"]
        if result["generation_ms"] is not None:
            meta.append(f"Model süresi {format_duration(result['generation_ms'])}")
        meta += [mode_label(result["mode"]), f"{len(sources)} kaynak"]
        st.html(f'<div class="nb-meta">{escape(" · ".join(meta))}</div>')
        _actions(turn, key)
