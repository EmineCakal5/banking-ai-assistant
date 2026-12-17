"""Dashboard figures: Plotly for plots, small HTML figures where a plot would add nothing."""

from html import escape

import plotly.graph_objects as go
import streamlit as st

from components.theme import FONT, PALETTE
from utils.formatting import MONTHS, format_date, format_number, format_percent

HEIGHT = 300
MARGIN = {"l": 8, "r": 24, "t": 12, "b": 8}
CONFIG = {"displayModeBar": False, "responsive": True, "scrollZoom": False}
TEAL_WASH = "rgba(13, 148, 136, 0.10)"
# Donut order keeps red away from amber. The ring wraps, so red sits beside teal.
# Both neighbour pairs passed the colour-vision checks in the dataviz validator.
STATUSES = (("answered", "Yanıtlandı", PALETTE["secondary"]),
            ("clarify", "Netleştirme istendi", PALETTE["warning"]),
            ("out_of_scope", "Kapsam dışı", PALETTE["muted"]),
            ("unanswered", "Kaynak bulunamadı", PALETTE["error"]))


def _axis(grid=False, **extra):
    return {"showgrid": grid, "gridcolor": PALETTE["grid"], "gridwidth": 1, "zeroline": False,
            "showline": False, "ticks": "", "ticklabelstandoff": 6, "fixedrange": True,
            "tickfont": {"color": PALETTE["muted"], "size": 12}, **extra}


def _layout(figure, **extra):
    """Shared chart chrome. Keyword arguments override the defaults."""
    settings = {
        "height": HEIGHT, "margin": MARGIN, "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)", "separators": ",.", "showlegend": False, "dragmode": False,
        "font": {"family": FONT, "size": 12, "color": PALETTE["muted"]},
        "hoverlabel": {"bgcolor": PALETTE["surface"], "bordercolor": PALETTE["border"],
                       "font": {"family": FONT, "size": 12, "color": PALETTE["text"]}}}
    figure.update_layout(**(settings | extra))
    return figure


def _count_axis(peak):
    """Whole-number ticks with headroom above the peak; small counts step by one."""
    return _axis(True, range=[0, max(peak, 1) * 1.2], tickformat=",d", automargin=True,
                 dtick=1 if peak <= 5 else None)


def _gap(count, length):
    """Bar gap that keeps each bar at most ~22px thick within the available length."""
    slot = length / max(count, 1)
    return min(0.92, max(0.25, 1 - 22 / slot))


def show(figure, key):
    st.plotly_chart(figure, config=CONFIG, theme=None, key=key, width="stretch")


def daily_figure(days):
    """days: list of (date, count). Categorical x so a date never becomes a time axis."""
    short = len(days) > 4  # Full "17 Ara 2026" labels collide beyond four days; hover keeps them.
    labels = [f"{d.day} {MONTHS[d.month - 1]}" if short else format_date(d) for d, _ in days]
    counts = [count for _, count in days]
    figure = go.Figure(go.Scatter(
        x=labels, y=counts, customdata=[format_date(d) for d, _ in days],
        mode="lines+markers" if len(days) <= 14 else "lines",
        line={"color": PALETTE["secondary"], "width": 2},
        marker={"size": 8, "color": PALETTE["secondary"],
                "line": {"color": PALETTE["surface"], "width": 2}},
        fill="tozeroy", fillcolor=TEAL_WASH, cliponaxis=False,
        hovertemplate="%{customdata}<br><b>%{y:,d} soru</b><extra></extra>"))
    return _layout(figure, hovermode="x",
                   xaxis=_axis(type="category", automargin=True, showspikes=True, spikemode="across",
                               spikethickness=1, spikecolor=PALETTE["border"], spikedash="solid"),
                   yaxis=_count_axis(max(counts)))


def status_items(answered, unresolved):
    counts = dict(unresolved, answered=answered)
    return [(label, counts.get(key, 0), color) for key, label, color in STATUSES
            if counts.get(key, 0)]


def status_figure(items):
    total = sum(value for _, value, _ in items)
    figure = go.Figure(go.Pie(
        labels=[label for label, _, _ in items], values=[value for _, value, _ in items],
        customdata=[f"{format_number(v)} · {format_percent(100 * v / total, 1)}" for _, v, _ in items],
        marker={"colors": [color for _, _, color in items],
                "line": {"color": PALETTE["surface"], "width": 2}},
        hole=0.7, sort=False, direction="clockwise", textinfo="none",
        hovertemplate="%{label}<br><b>%{customdata}</b><extra></extra>"))
    figure.add_annotation(text=f"<b>{format_number(total)}</b><br>soru", showarrow=False,
                          font={"size": 20, "color": PALETTE["text"], "family": FONT})
    return _layout(figure, margin={"l": 8, "r": 8, "t": 8, "b": 8})


def legend_markup(items):
    total = sum(value for _, value, _ in items)
    rows = "".join(
        f'<li><span class="nb-swatch" style="background:{color}"></span>'
        f'<span class="nb-legend-label">{escape(label)}</span>'
        f'<span class="nb-legend-value">{format_number(value)}</span>'
        f'<span class="nb-legend-share">{format_percent(100 * value / total)}</span></li>'
        for label, value, color in items)
    return f'<ul class="nb-legend">{rows}</ul>'


def bar_figure(values, unit="soru", horizontal=True):
    """One series, one hue. Sorted by value, labelled at the bar end."""
    items = sorted(values.items(), key=lambda item: (-item[1], str(item[0])))
    labels = [str(name) for name, _ in items]
    counts = [count for _, count in items]
    peak = max(counts)
    text = [format_number(count) for count in counts]
    marker = {"color": PALETTE["secondary"], "cornerradius": 4}
    plot_height = HEIGHT - MARGIN["t"] - MARGIN["b"]
    if horizontal:
        figure = go.Figure(go.Bar(
            x=counts[::-1], y=labels[::-1], orientation="h", marker=marker, text=text[::-1],
            textposition="outside", cliponaxis=False, textfont={"color": PALETTE["text"]},
            hovertemplate=f"%{{y}}<br><b>%{{x:,d}} {unit}</b><extra></extra>"))
        return _layout(figure, bargap=_gap(len(items), plot_height - 20),
                       xaxis=_axis(range=[0, peak * 1.22], showticklabels=False),
                       yaxis=_axis(type="category", automargin=True,
                                   tickfont={"color": PALETTE["text"], "size": 12}))
    figure = go.Figure(go.Bar(
        x=labels, y=counts, marker=marker, text=text, textposition="outside", cliponaxis=False,
        textfont={"color": PALETTE["text"]},
        hovertemplate=f"%{{x}}<br><b>%{{y:,d}} {unit}</b><extra></extra>"))
    return _layout(figure, bargap=_gap(len(items), 520),
                   xaxis=_axis(type="category", automargin=True, tickfont={"color": PALETTE["text"], "size": 12}),
                   yaxis=_count_axis(peak))


def single_day_markup(day, count):
    return ('<div class="nb-single">'
            f'<div class="nb-single-value">{format_number(count)}</div>'
            f'<div class="nb-single-label">soru · {escape(format_date(day))}</div>'
            '<p>Seçilen dönem tek gün içeriyor. Eğilim için daha uzun bir dönem seçin.</p></div>')


def satisfaction_markup(positive, negative):
    votes = positive + negative
    if not votes:
        return ('<div class="nb-empty-inline"><strong>Henüz veri yok</strong>'
                '<p>Bu dönemde yanıtlara geri bildirim verilmedi.</p></div>')
    share = 100 * positive / votes
    caution = ('<p class="nb-note">Küçük örneklem: oran tek başına genellenemez.</p>'
               if votes < 10 else "")
    return ('<div class="nb-meter-figure">'
            f'<div class="nb-meter-value">{format_percent(share, 0 if share.is_integer() else 1)}'
            '<span>olumlu geri bildirim</span></div>'
            f'<div class="nb-meter" role="meter" aria-valuemin="0" aria-valuemax="100" '
            f'aria-valuenow="{share:.1f}" aria-label="Olumlu geri bildirim oranı">'
            f'<i style="width:{share:.1f}%"></i></div>'
            f'<div class="nb-meter-foot"><span>n = {format_number(votes)} geri bildirim</span>'
            f'<span>{format_number(positive)} olumlu · {format_number(negative)} olumsuz</span></div>'
            f'{caution}</div>')


def ranked_markup(rows, limit=8):
    """rows: (document_id, title, count). A ranked list with a thin bar per row."""
    rows = sorted(rows, key=lambda row: (-row[2], row[0]))[:limit]
    peak = max(row[2] for row in rows)
    body = "".join(
        f'<tr><td class="nb-rank-no">{rank}</td>'
        f'<td><div class="nb-rank-name"><strong>{escape(code)}</strong>'
        f'<span>{escape(title)}</span></div>'
        f'<div class="nb-rank-bar"><i style="width:{100 * count / peak:.1f}%"></i></div></td>'
        f'<td class="nb-num">{format_number(count)}</td></tr>'
        for rank, (code, title, count) in enumerate(rows, 1))
    return ('<table class="nb-rank"><thead><tr><th scope="col">#</th>'
            '<th scope="col">Doküman</th><th scope="col" class="nb-num">Kaynak gösterimi</th>'
            f'</tr></thead><tbody>{body}</tbody></table>')


def table_markup(headers, rows):
    head = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in row) + "</tr>"
                   for row in rows)
    return f'<table class="nb-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'
