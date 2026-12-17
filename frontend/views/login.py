"""Sign-in screen. The key is checked by the API and never displayed."""

import streamlit as st

from components.icons import logo
from services import session
from services.api_client import ApiError


def _attempt(key=None):
    try:
        session.sign_in(key)
    except (OSError, ValueError, KeyError):
        st.error("API hazır değil. Önce NovaBank hizmetini başlatın.", icon=":material/cloud_off:")
        return
    except ApiError as error:
        st.error(error.message, icon=":material/key_off:")
        return
    st.rerun()


def render():
    st.set_page_config(layout="centered")
    with st.container(key="login_card"):
        st.html(f'<div class="nb-login-head">{logo(40)}<div><strong>NovaBank</strong>'
                '<span>AI Knowledge Platform</span></div></div>'
                '<h1 class="nb-login-title">Kurum içi bilgi asistanına giriş</h1>'
                '<p class="nb-login-text">Prosedür sorularınızı yetkili ve güncel kaynaklarla '
                'yanıtlayan asistana erişmek için bir profil seçin.</p>')
        if st.button("Demo profiliyle devam et · Müşteri Hizmetleri", type="primary",
                     icon=":material/login:", width="stretch", key="demo_sign_in"):
            _attempt()
        st.html('<div class="nb-divider"><span>veya erişim anahtarı ile</span></div>')
        with st.form("key_sign_in", border=False, enter_to_submit=True):
            key = st.text_input("Erişim anahtarı", type="password", max_chars=200,
                                placeholder="Size verilen demo anahtarını yapıştırın",
                                help="Anahtarlar API ilk açıldığında yerel olarak üretilir. "
                                     "README › Local identities bölümüne bakın.")
            submitted = st.form_submit_button("Anahtarla giriş yap", icon=":material/key:",
                                              width="stretch")
        if submitted:
            if key.strip():
                _attempt(key.strip())
            else:
                st.warning("Erişim anahtarını girin veya demo profiliyle devam edin.")
        st.html('<p class="nb-login-foot">Kurgusal eğitim ortamı. Gerçek müşteri bilgisi '
                'girmeyin ve anahtarınızı kimseyle paylaşmayın.</p>')
