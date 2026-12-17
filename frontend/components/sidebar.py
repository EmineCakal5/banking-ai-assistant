"""Workspace navigation, profile summary and session actions."""

from html import escape

import streamlit as st

from components.icons import logo
from services import session
from utils.formatting import initials

WORKSPACE = ("assistant", "documents", "dashboard")


def _link(pages, name, current):
    active = pages[name].url_path == current.url_path
    with st.container(key="nav_active" if active else f"nav_{name}"):
        st.page_link(pages[name], width="stretch")


def render(user, pages, current):
    with st.sidebar:
        st.html(f'<div class="nb-brand">{logo(38)}<div><strong>NovaBank</strong>'
                '<span>AI Knowledge Platform</span></div></div>')
        if st.button("Yeni sohbet", icon=":material/add:", type="primary", width="stretch",
                     key="new_chat"):
            session.new_chat()
            st.switch_page(pages["assistant"])
        st.html('<div class="nb-nav-label">Çalışma alanı</div>')
        for name in WORKSPACE:
            if name in pages:
                _link(pages, name, current)

        with st.container(key="sidebar_footer"):
            online = session.connected()
            state = "online" if online else "offline"
            label = "API bağlantısı aktif" if online else "API'ye ulaşılamıyor"
            st.html(f'<div class="nb-status nb-status-{state}" role="status">'
                    f'<span class="nb-dot" aria-hidden="true"></span>{label}</div>'
                    '<div class="nb-profile">'
                    f'<div class="nb-avatar" aria-hidden="true">{escape(initials(user.department))}</div>'
                    f'<div><strong>{escape(user.department)}</strong>'
                    f'<span>{escape(user.role)}</span></div></div>')
            _link(pages, "settings", current)
            st.button("Oturumu kapat", icon=":material/logout:", type="tertiary",
                      width="stretch", key="sign_out", on_click=session.sign_out)
