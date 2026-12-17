"""Read-only profile and system information, plus the two session actions."""

from html import escape

import streamlit as st

from components.chat_message import mode_label
from components.header import card_title, page_header
from services import api_client, session
from utils.formatting import format_number

MODELS = {
    "lexical": "Model kullanılmıyor · Türkçe sözcük eşleşmesi",
    "e5": "multilingual-e5-small (yerel ONNX, sıralama)",
    "e5+smol": "multilingual-e5-small sıralama + SmolLM2-135M-Instruct aday seçimi (yerel ONNX)",
}


def _api_version():
    if "api_version" not in st.session_state:
        st.session_state["api_version"] = api_client.api_version()
    return st.session_state["api_version"]


def _clear_chat():
    session.new_chat()
    st.toast("Sohbet geçmişi temizlendi.", icon=":material/check_circle:")


READ_ONLY = ' <span class="nb-readonly">Salt okunur</span>'


def _rows(rows):
    items = "".join(f"<div><dt>{escape(label)}</dt><dd>{escape(str(value))}"
                    f"{READ_ONLY if locked else ''}</dd></div>" for label, value, locked in rows)
    st.html(f'<dl class="nb-settings">{items}</dl>')


def render():
    st.set_page_config(layout="centered")
    user = session.current()
    page_header("Ayarlar", "Profil, bağlantı ve oturum bilgileri.", eyebrow="Hesap")

    with st.container(border=True, key="card_profile"):
        card_title("Profil", "Roller sunucu tarafında tanımlanır ve bu ekrandan değiştirilemez.")
        _rows([("Aktif rol", user.role, True), ("Departman", user.department, True),
               ("Profil kimliği", user.profile, True)])

    with st.container(border=True, key="card_auth"):
        card_title("Kimlik doğrulama")
        _rows([("Yöntem", "Yerel demo erişim anahtarı (X-API-Key başlığı)", True),
               ("Anahtar", "Gizli · ekranda gösterilmez", True),
               ("Oturum kaynağı", "Kişisel anahtar" if user.personal else "Varsayılan demo profili",
                False)])
        st.caption("Profil değiştirmek için oturumu kapatın ve başka bir anahtarla giriş yapın. "
                   "Oturum kapanınca sohbet ve ekran verileri temizlenir.")
        st.button("Oturumu kapat ve profil değiştir", icon=":material/switch_account:",
                  key="settings_sign_out", on_click=session.sign_out)

    with st.container(border=True, key="card_system"):
        card_title("Sistem")
        mode = st.session_state.get("last_mode")
        _rows([
            ("API bağlantısı", "Aktif" if session.connected() else "Ulaşılamıyor", True),
            ("API adresi", api_client.BASE, True),
            ("API sürümü", _api_version() or "Okunamadı", True),
            ("Arama modu", mode_label(mode) if mode else "Henüz soru sorulmadı", True),
            ("Model", MODELS.get((mode or "").removesuffix("-fallback"), "—") if mode else "—", True),
            ("Arayüz", f"Streamlit {st.__version__}", True)])
        st.caption("Arama modu ve model bilgisi bu oturumdaki son yanıttan okunur. "
                   "Sunucu yapılandırması (NOVA_MODELS) API tarafında belirlenir.")

    with st.container(border=True, key="card_chat"):
        card_title("Sohbet")
        count = len(session.history())
        st.caption(f"Bu oturumda {format_number(count)} soru-yanıt tutuluyor. Sorular yalnızca "
                   "tarayıcı oturumunda saklanır, analitik tablolarına yazılmaz.")
        st.button("Sohbeti temizle", icon=":material/delete_sweep:", disabled=not count,
                  key="settings_clear_chat", on_click=_clear_chat)
