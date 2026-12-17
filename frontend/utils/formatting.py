"""Turkish display formatting and date windows. Pure functions, no Streamlit imports."""

import re
from datetime import date, timedelta

MONTHS = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")
PRESETS = ("Bugün", "Son 7 Gün", "Son 30 Gün", "Özel Aralık")
_MARKDOWN = re.compile(r"([\\`*_{}\[\]()<>#+\-.!|~$:])")
_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9“\"'(])")


def as_date(value):
    return value if isinstance(value, date) else date.fromisoformat(str(value)[:10])


def format_date(value):
    """17 Ara 2026"""
    day = as_date(value)
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def format_number(value, digits=0):
    """Turkish grouping and decimal separators: 1.234,5"""
    text = f"{value:,.{digits}f}"
    return text.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


def format_percent(value, digits=0):
    """Turkish places the percent sign first: %85,5"""
    return "%" + format_number(value, digits)


def format_duration(ms):
    """Server-side latency in a readable unit. Sub-second values stay in ms."""
    if ms is None:
        return "—"
    if ms < 1000:
        return f"{format_number(ms)} ms"
    return f"{format_number(ms / 1000, 1)} sn"


def split_steps(text):
    """Split a verbatim procedure passage into its sentences without changing any word."""
    return [part.strip() for part in _SENTENCE.split(text.strip()) if part.strip()]


def escape_markdown(text):
    """Render untrusted text literally inside Markdown (no links, images or emphasis)."""
    return _MARKDOWN.sub(r"\\\1", str(text)).replace("\n", "  \n")


def initials(text):
    letters = [word[0] for word in str(text).split() if word[:1].isalpha()]
    return ("".join(letters[:2]) or "?").upper()


def date_window(preset, today, custom=None):
    """Return the inclusive (start, end) range for a preset."""
    if preset == "Bugün":
        return today, today
    if preset == "Son 7 Gün":
        return today - timedelta(days=6), today
    if preset == "Son 30 Gün":
        return today - timedelta(days=29), today
    if custom and len(custom) == 2 and custom[0] <= custom[1]:
        return custom[0], custom[1]
    return None


def previous_window(start, end):
    """The equally long range immediately before (start, end)."""
    length = (end - start).days + 1
    return start - timedelta(days=length), start - timedelta(days=1)


def fill_days(daily, start, end):
    """Every day in the range with its real count. Days without questions are zero."""
    counts = {as_date(day): count for day, count in daily.items()}
    days = []
    current = start
    while current <= end:
        days.append((current, counts.get(current, 0)))
        current += timedelta(days=1)
    return days


def paginate(items, page, size):
    """Return the requested page (1-based, clamped) and the page count."""
    pages = max(1, -(-len(items) // size))
    page = min(max(1, page), pages)
    return items[(page - 1) * size: page * size], page, pages
