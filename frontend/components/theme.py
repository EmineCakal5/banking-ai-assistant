"""Design tokens for custom HTML and charts. Streamlit widgets use .streamlit/config.toml."""

from functools import lru_cache
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LOGO = ASSETS / "logo.svg"
FONT = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

PALETTE = {
    # Brand palette. Use these for marks, fills and large type.
    "primary": "#0F2744",
    "secondary": "#0D9488",
    "accent": "#14B8A6",
    "background": "#F5F7FA",
    "surface": "#FFFFFF",
    "text": "#172B4D",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "success": "#16A34A",
    "warning": "#D97706",
    "error": "#DC2626",
    # Accessible variants for small text (WCAG AA 4.5:1 on their usual surface).
    "muted-strong": "#475569",
    "teal-text": "#0F766E",
    "success-text": "#15803D",
    "warning-text": "#B45309",
    "error-text": "#B91C1C",
    # Quiet tints for active states, icon wells, tracks and gridlines.
    "teal-soft": "#E6F6F4",
    "teal-track": "#D5F0EC",
    "primary-soft": "#E8EDF4",
    "success-soft": "#E8F6EC",
    "warning-soft": "#FFF4E5",
    "error-soft": "#FDECEC",
    "grid": "#EEF2F6",
}


@lru_cache(maxsize=1)
def _stylesheet():
    tokens = ";".join(f"--nb-{name}:{value}" for name, value in PALETTE.items())
    css = (ASSETS / "styles.css").read_text(encoding="utf-8")
    return f"<style>:root{{{tokens};--nb-font:{FONT}}}\n{css}</style>"


def load_styles():
    st.html(_stylesheet())


def page_width(pixels):
    """Cap the readable width of a wide page. The rule is removed when the page changes."""
    st.html(f'<style>[data-testid="stMainBlockContainer"]{{max-width:{int(pixels)}px}}</style>')

