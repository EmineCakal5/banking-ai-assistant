"""Usage and performance report for the reviewer profile. Aggregates only."""

from datetime import datetime, timedelta, timezone

import streamlit as st

from components import charts
from components.header import card_title, page_header
from components.icons import icon
from components.theme import page_width
from components.metric_card import metric_card, metric_row
from services import session
from services.api_client import ApiError
from utils.formatting import (PRESETS, date_window, fill_days, format_date, format_duration,
                              format_number, format_percent, previous_window)


def _period():
    today = datetime.now(timezone.utc).date()
    with st.container(horizontal=True, vertical_alignment="bottom", key="dashboard_filters"):
        preset = st.segmented_control("Dönem", PRESETS, default="Son 7 Gün", required=True,
                                      key="dashboard_preset")
        custom = None
        if preset == "Özel Aralık":
            custom = st.date_input("Tarih aralığı", value=(today - timedelta(days=6), today),
                                   max_value=today, format="DD.MM.YYYY", key="dashboard_range")
        st.space("stretch")
        if st.button("Yenile", icon=":material/refresh:", key="dashboard_refresh"):
            session.clear_cache()
    return date_window(preset or "Son 7 Gün", today, custom)


def _load(start, end):
    params = {"start": start.isoformat(), "end": end.isoformat()}
    before = previous_window(start, end)
    return (session.cached("/metrics", params), session.cached("/analytics/categories", params),
            session.cached("/analytics/unanswered", params),
            session.cached("/metrics", {"start": before[0].isoformat(), "end": before[1].isoformat()}))


def _difference(now, before, better=None, fmt=format_number):
    """Signed change against the previous period. better: 'up', 'down' or None (neutral)."""
    if before is None or now is None:
        return None
    change = now - before
    if not change:
        return ("Önceki dönemle aynı", "neutral")
    sentiment = "neutral" if better is None else (
        "good" if (change > 0) == (better == "up") else "bad")
    sign = "+" if change > 0 else "−"
    return (f"Önceki döneme göre {sign}{fmt(abs(change))}", sentiment)


def _kpis(stats, previous):
    total, answered, votes = stats["total"], stats["answered"], stats["positive"] + stats["negative"]
    prior = previous if previous["total"] else None
    prior_votes = prior and prior["positive"] + prior["negative"]
    satisfaction = stats["satisfaction"]
    cards = [
        metric_card("Toplam soru", format_number(total), "chat",
                    delta=_difference(total, prior and prior["total"]),
                    note=None if prior else "Önceki dönemde kayıt yok"),
        metric_card("Yanıtlanan", format_number(answered), "check", tone="success",
                    delta=_difference(answered, prior and prior["answered"]),
                    note=f"Yanıt oranı {format_percent(100 * answered / total)}" if total else None),
        metric_card("Yanıtsız", format_number(stats["unanswered"]), "question", tone="error",
                    delta=_difference(stats["unanswered"], prior and prior["unanswered"]),
                    note="Netleştirme, kaynak yok ve kapsam dışı"),
        metric_card("Ortalama yanıt süresi", format_duration(stats["mean_ms"]), "clock",
                    tone="secondary", empty=stats["mean_ms"] is None,
                    delta=_difference(stats["mean_ms"], prior and prior["mean_ms"], "down",
                                      format_duration),
                    note="Sunucu ölçümü · ağ ve ekran süresi hariç"),
        metric_card("Kullanıcı memnuniyeti",
                    "Henüz veri yok" if satisfaction is None else format_percent(
                        satisfaction, 0 if float(satisfaction).is_integer() else 1),
                    "thumb", tone="success", empty=satisfaction is None,
                    delta=_difference(satisfaction, prior and prior["satisfaction"], "up",
                                      lambda points: f"{format_number(points, 1)} puan")
                    if prior_votes else None,
                    note=f"n = {format_number(votes)} geri bildirim" if votes else
                    "Bu dönemde geri bildirim yok"),
        metric_card("Geri bildirim sayısı", format_number(votes), "message", tone="secondary",
                    delta=_difference(votes, prior_votes if prior else None),
                    note=f"{format_number(stats['positive'])} olumlu · "
                         f"{format_number(stats['negative'])} olumsuz"),
    ]
    metric_row(cards, "Temel göstergeler")


def _card(key, title, subtitle):
    container = st.container(border=True, key=f"card_{key}")
    with container:
        card_title(title, subtitle)
    return container


def _charts(stats, categories, unresolved, start, end):
    days = fill_days(stats["daily"], start, end)
    statuses = charts.status_items(stats["answered"], unresolved)
    with st.container(key="dashboard_charts"):  # Styled hook: rows stack when the area is narrow.
        _chart_rows(stats, categories, days, statuses)


def _chart_rows(stats, categories, days, statuses):
    left, right = st.columns(2, gap="medium")
    with left, _card("daily", "Günlük soru sayısı", "Seçilen dönemdeki her gün, UTC"):
        if len(days) == 1:
            st.html(charts.single_day_markup(*days[0]))
        else:
            charts.show(charts.daily_figure(days), "chart_daily")
    with right, _card("status", "Yanıt durumları", "Tüm soruların sonuç dağılımı"):
        figure, legend = st.columns([1.1, 1], vertical_alignment="center")
        with figure:
            charts.show(charts.status_figure(statuses), "chart_status")
        legend.html(charts.legend_markup(statuses))

    left, right = st.columns(2, gap="medium")
    with left, _card("categories", "En çok sorulan kategoriler",
                     "Yanıtlanmayan sorular “Diğer” olarak sayılır"):
        charts.show(charts.bar_figure(categories), "chart_categories")
    with right, _card("departments", "Departman bazlı kullanım", "Profilin departmanına göre"):
        charts.show(charts.bar_figure(stats["departments"], horizontal=False), "chart_departments")

    titles = {doc["document_id"]: doc["title"] for doc in session.documents()}
    left, right = st.columns(2, gap="medium")
    with left, _card("satisfaction", "Kullanıcı memnuniyeti", "Olumlu oy / toplam oy"):
        st.html(charts.satisfaction_markup(stats["positive"], stats["negative"]))
    with right, _card("documents", "En çok kullanılan dokümanlar",
                      "Yanıtlarda kaynak olarak gösterilme sayısı"):
        rows = [(code, titles.get(code, "—"), count) for code, count in stats["documents"].items()]
        if rows:
            st.html(charts.ranked_markup(rows))
        else:
            st.html('<div class="nb-empty-inline"><strong>Henüz veri yok</strong>'
                    '<p>Bu dönemde kaynak gösterilen yanıt yok.</p></div>')

    with st.expander("Grafik verilerini tablo olarak görüntüle", icon=":material/table:",
                     key="dashboard_tables"):
        a, b = st.columns(2, gap="medium")
        a.html(charts.table_markup(["Gün", "Soru"], [(format_date(d), c) for d, c in days]))
        b.html(charts.table_markup(["Durum", "Soru"], [(label, v) for label, v, _ in statuses]) +
               charts.table_markup(["Kategori", "Soru"], sorted(categories.items())) +
               charts.table_markup(["Departman", "Soru"], sorted(stats["departments"].items())))


def render():
    st.set_page_config(layout="wide")
    page_width(1360)
    page_header("Performans ve Kullanım Analizi",
                "Yerel demo verileri. Kullanıcı kabul testi veya pilot sonucu değildir.",
                eyebrow="Raporlar")
    window = _period()
    if window is None:
        st.info("Özel aralık için başlangıç ve bitiş tarihlerini seçin.", icon=":material/date_range:")
        return
    start, end = window
    try:
        stats, categories, unresolved, previous = _load(start, end)
    except ApiError as error:
        if error.status == 403:
            st.html(f'<div class="nb-empty">{icon("lock", 28)}<strong>Raporlama yetkisi gerekiyor</strong>'
                    '<p>Bu alan yalnızca Raporlama İnceleyicisi profiline açıktır.</p></div>')
        else:
            st.error(error.message, icon=":material/cloud_off:")
        return

    label = format_date(start) if start == end else f"{format_date(start)} – {format_date(end)}"
    st.html(f'<div class="nb-period">{icon("calendar", 16)}<span>{label}</span>'
            '<span class="nb-period-note">Karşılaştırma: eşit uzunluktaki önceki dönem</span></div>')
    _kpis(stats, previous)
    if not stats["total"]:
        st.html(f'<div class="nb-empty">{icon("chart", 28)}<strong>Bu dönemde kayıtlı soru yok</strong>'
                '<p>Farklı bir dönem seçin veya Bilgi Asistanı ile soru sorun.</p></div>')
        return
    _charts(stats, categories, unresolved, start, end)
