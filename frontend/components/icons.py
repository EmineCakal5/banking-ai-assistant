"""Minimal stroke icons for custom HTML. Widgets use Streamlit's Material Symbols.

st.html sanitises markup and removes inline <svg>, so each icon is an <img> with a
data URI. That keeps the sanitiser on and needs no JavaScript.
"""

from base64 import b64encode
from functools import lru_cache

from components.theme import LOGO, PALETTE

_PATHS = {
    "chat": '<path d="M20 11.5a7.5 7.5 0 0 1-10.9 6.7L4 19.5l1.3-4.6A7.5 7.5 0 1 1 20 11.5z"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="m8.5 12.2 2.4 2.4 4.6-5.1"/>',
    "question": '<circle cx="12" cy="12" r="8.5"/><path d="M9.7 9.6a2.4 2.4 0 1 1 3.3 2.2c-.6.3-1 .8-1 1.5v.4"/>'
                '<path d="M12 16.6h.01"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 1.8"/>',
    "thumb": '<path d="M7.5 10.5V20H4.5v-9.5z"/><path d="M7.5 10.5 11 4a2 2 0 0 1 2.2 2v3.5h5a2 2 0 0 1 2 '
             '2.4l-1.2 6.2A2 2 0 0 1 17 20H7.5"/>',
    "message": '<path d="M4.5 5h15v10.5H9L4.5 19.5z"/><path d="M8.5 9h7M8.5 12h4"/>',
    "document": '<path d="M14 3.5H7.5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2V8z"/>'
                '<path d="M14 3.5V8h4.5M9 12.5h6M9 16h4"/>',
    "folder": '<path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>',
    "calendar": '<rect x="4" y="5.5" width="16" height="14" rx="2"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>',
    "chart": '<path d="M4.5 19.5h15"/><path d="M7.5 16v-4M12 16V8M16.5 16v-6"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/>',
    "copy": '<rect x="8.5" y="8.5" width="11" height="11" rx="2"/>'
            '<path d="M15.5 8.5V6.5a2 2 0 0 0-2-2h-7a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h2"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="9.5" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
}


def _data_uri(svg):
    return "data:image/svg+xml;base64," + b64encode(svg.encode("utf-8")).decode("ascii")


@lru_cache(maxsize=128)
def icon(name, size=20, tone="teal-text"):
    """A decorative icon in one palette colour. Meaning always comes from adjacent text."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{PALETTE[tone]}" stroke-width="1.8" stroke-linecap="round" '
           f'stroke-linejoin="round">{_PATHS[name]}</svg>')
    return f'<img class="nb-icon" src="{_data_uri(svg)}" width="{size}" height="{size}" alt="">'


@lru_cache(maxsize=4)
def logo(size=38):
    return (f'<img class="nb-logo" src="{_data_uri(LOGO.read_text(encoding="utf-8"))}" '
            f'width="{size}" height="{size}" alt="">')
