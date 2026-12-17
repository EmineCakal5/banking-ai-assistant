"""Knowledge assistant: welcome screen, conversation and the question flow."""

import streamlit as st

from components.chat_message import AVATAR, assistant_message, user_message
from components.icons import logo
from services import session
from services.api_client import ApiError
from utils.procedures import visible_suggestions

PLACEHOLDER = "Bir prosedür veya işlem hakkında soru sorun..."
OUTCOMES = {"clarify": "Netleştirme gerekiyor", "unanswered": "Doğrulanabilir kaynak bulunamadı",
            "out_of_scope": "Kapsam dışı talep"}


def _welcome():
    st.html(f'<section class="nb-hero"><div class="nb-hero-mark">{logo(52)}</div>'
            '<h1>Size nasıl yardımcı olabilirim?</h1>'
            '<p>Banka prosedürleri ve operasyonel süreçler hakkında sorularınızı sorun. '
            'Yanıtları ilgili kaynaklarla birlikte inceleyin.</p></section>')
    cards = visible_suggestions(session.documents())
    if not cards:
        return
    st.html('<div class="nb-section-label">Önerilen konular</div>')
    for start in range(0, len(cards), 3):
        for column, card in zip(st.columns(3, gap="small"), cards[start:start + 3]):
            column.button(f"**{card['title']}**  \n{card['question']}", icon=card["icon"],
                          key=f"suggest_{card['document_id']}", width="stretch",
                          on_click=session.ask_later, args=(card["question"],))


def _compact_header():
    st.html(f'<div class="nb-chat-header"><span class="nb-chat-mark">{logo(34)}</span>'
            '<div><strong>Bilgi Asistanı</strong>'
            '<span>Yanıtlar yetkili ve yürürlükteki prosedürlerden alınır.</span></div></div>')


def _outcome(result):
    count = len(result["sources"])
    if result["status"] == "answered" and count:
        return f"{count} kaynak bulundu"
    return OUTCOMES.get(result["status"], "Yanıt hazır")


def _ask(question):
    user_message(question, "pending")
    with st.chat_message("assistant", avatar=AVATAR):
        with st.status("İlgili prosedürler aranıyor…", expanded=False) as status:
            try:
                result = session.api("/ask", "POST", {"question": question})
            except ApiError as error:
                status.update(label="Soru gönderilemedi", state="error")
                st.session_state["notice"] = error.message
                st.rerun()
            status.update(label=_outcome(result), state="complete")
    session.remember(question, result)
    st.rerun()


def render():
    st.set_page_config(layout="centered")
    turns = session.history()
    typed = st.chat_input(PLACEHOLDER, max_chars=500, key="chat_input")
    question = typed or st.session_state.pop("pending_prompt", None)
    notice = st.session_state.pop("notice", None)

    if turns or question:
        _compact_header()
    else:
        _welcome()
    if notice:
        st.warning(f"Soru gönderilmedi. {notice}", icon=":material/privacy_tip:")

    documents = session.documents_by_id()
    for turn in turns:
        key = turn["result"]["interaction_id"]
        user_message(turn["question"], key)
        assistant_message(turn, key, documents)
    if question:
        _ask(question)
