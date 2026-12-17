"""NovaBank Turkish knowledge assistant. All document visibility is decided by the API."""

import streamlit as st

from components import sidebar
from components.theme import LOGO, load_styles
from services import session
from views import assistant, dashboard, documents, login, settings

st.set_page_config(page_title="NovaBank · AI Knowledge Platform", page_icon=str(LOGO),
                   layout="wide", initial_sidebar_state=264)
load_styles()

user = session.current()
if user is None:
    st.navigation([st.Page(login.render, title="Giriş", url_path="giris", default=True)],
                  position="hidden").run()
    st.stop()

# Pages are registered per profile. The API still rejects any call the profile may not make.
pages = {
    "assistant": st.Page(assistant.render, title="Bilgi Asistanı", icon=":material/forum:",
                         url_path="asistan", default=True),
    "documents": st.Page(documents.render, title="Prosedürler", icon=":material/menu_book:",
                         url_path="prosedurler"),
}
if user.can_review:
    pages["dashboard"] = st.Page(dashboard.render, title="Raporlar",
                                 icon=":material/monitoring:", url_path="raporlar")
pages["settings"] = st.Page(settings.render, title="Ayarlar", icon=":material/settings:",
                            url_path="ayarlar")
st.session_state["pages"] = pages

current = st.navigation(list(pages.values()), position="hidden")
sidebar.render(user, pages, current)
current.run()
