"""Consistent page and section headings."""

from html import escape

import streamlit as st


def page_header(title, subtitle=None, eyebrow=None):
    parts = ['<header class="nb-page-header">']
    if eyebrow:
        parts.append(f'<div class="nb-eyebrow">{escape(eyebrow)}</div>')
    parts.append(f"<h1>{escape(title)}</h1>")
    if subtitle:
        parts.append(f"<p>{escape(subtitle)}</p>")
    parts.append("</header>")
    st.html("".join(parts))


def card_title(title, subtitle=None):
    note = f"<p>{escape(subtitle)}</p>" if subtitle else ""
    st.html(f'<div class="nb-card-title"><h3>{escape(title)}</h3>{note}</div>')
