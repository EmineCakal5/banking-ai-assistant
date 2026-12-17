"""Stat tiles: label, value, context and an optional comparison with a named period."""

from html import escape

import streamlit as st

from components.icons import icon

ICON_TONES = {"primary": "primary", "secondary": "teal-text", "success": "success-text",
              "error": "error-text"}


def metric_card(label, value, icon_name, tone="primary", note=None, delta=None, empty=False):
    """delta is (text, sentiment) where sentiment is good, bad or neutral."""
    foot = ""
    if delta:
        text, sentiment = delta
        foot += f'<span class="nb-delta nb-delta-{sentiment}">{escape(text)}</span>'
    if note:
        foot += f'<span class="nb-kpi-note">{escape(note)}</span>'
    value_class = "nb-kpi-value nb-kpi-empty" if empty else "nb-kpi-value"
    return (f'<article class="nb-kpi nb-tone-{tone}">'
            f'<div class="nb-kpi-head">'
            f'<span class="nb-kpi-icon">{icon(icon_name, 18, ICON_TONES[tone])}</span>'
            f'<span class="nb-kpi-label">{escape(label)}</span></div>'
            f'<div class="{value_class}">{escape(str(value))}</div>'
            f'<div class="nb-kpi-foot">{foot}</div></article>')


def metric_row(cards, label):
    st.html(f'<section class="nb-kpi-grid" aria-label="{escape(label, quote=True)}">'
            f'{"".join(cards)}</section>')
