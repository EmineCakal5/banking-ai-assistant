"""Frontend checks: pure helpers, design tokens, suggestion routing and Streamlit flows."""

import importlib
import re
import socket
import sys
import threading
import time
import tomllib
from datetime import date
from pathlib import Path

import httpx
import pytest
import uvicorn
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from backend.db import ROLES
from backend.ingest import load
from backend.main import create_app, local_keys
from backend.schemas import Procedure

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
# Streamlit runs frontend/app.py with its own folder on sys.path. Mirror that here.
sys.path.insert(0, str(FRONTEND))

from components import charts  # noqa: E402
from components.theme import PALETTE  # noqa: E402
from services.session import PROFILES  # noqa: E402
from utils import formatting as fmt  # noqa: E402
from utils import procedures  # noqa: E402


# ---------- Pure helpers ----------

def test_turkish_formatting():
    assert fmt.format_date(date(2026, 12, 17)) == "17 Ara 2026"
    assert fmt.format_date("2026-01-05") == "5 Oca 2026"
    assert fmt.format_number(1234567) == "1.234.567"
    assert fmt.format_number(1234.5, 1) == "1.234,5"
    assert fmt.format_percent(85.5, 1) == "%85,5"
    assert fmt.format_duration(12.4) == "12 ms"
    assert fmt.format_duration(1530) == "1,5 sn"
    assert fmt.format_duration(None) == "—"
    assert fmt.initials("Müşteri Hizmetleri") == "MH"


def test_steps_keep_every_source_word():
    for doc in load():
        steps = fmt.split_steps(doc.text)
        assert len(steps) >= 2, doc.document_id
        assert " ".join(steps) == " ".join(doc.text.split()), doc.document_id


def test_markdown_escaping_blocks_links_html_and_directives():
    hostile = "[tıkla](https://example.invalid) <img src=x> **kalın** $x$ :red[a] `kod` # başlık"
    escaped = fmt.escape_markdown(hostile)
    assert re.search(r"(?<!\\)[\[\]()<>*$:`#]", escaped) is None


def test_date_windows_days_and_pages():
    today = date(2026, 12, 17)
    assert fmt.date_window("Bugün", today) == (today, today)
    assert fmt.date_window("Son 7 Gün", today) == (date(2026, 12, 11), today)
    assert fmt.date_window("Son 30 Gün", today)[0] == date(2026, 11, 18)
    assert fmt.date_window("Özel Aralık", today, (date(2026, 12, 1),)) is None
    assert fmt.date_window("Özel Aralık", today, (date(2026, 12, 1), today)) == (date(2026, 12, 1), today)
    assert fmt.previous_window(date(2026, 12, 11), today) == (date(2026, 12, 4), date(2026, 12, 10))
    assert fmt.fill_days({"2026-12-16": 3}, date(2026, 12, 15), today) == [
        (date(2026, 12, 15), 0), (date(2026, 12, 16), 3), (today, 0)]
    assert fmt.paginate(list(range(13)), 2, 12) == ([12], 2, 2)
    assert fmt.paginate([], 5, 12) == ([], 1, 1)


def test_library_helpers_and_upload_parser():
    docs = [doc.model_dump(mode="json") for doc in load()]
    assert [d["document_id"] for d in procedures.filter_documents(docs, "kayip")] == ["NB-101"]
    assert [d["document_id"] for d in procedures.filter_documents(docs, "nb-112")] == ["NB-112"]
    assert {d["category"] for d in procedures.filter_documents(docs, category="Kart")} == {"Kart"}
    assert procedures.filter_documents(docs, access="operations")[0]["document_id"] == "NB-112"
    assert procedures.filter_documents(docs, version=2) == []
    assert procedures.sort_documents(docs, procedures.SORT_OPTIONS[1])[0]["title"] == "Adres güncelleme"
    parsed = procedures.parse_procedure((ROOT / "data/documents/NB-101.md").read_bytes())
    assert Procedure(**parsed) == load()[0]
    for broken in [b"no front matter", b"\xff\xfe", b"---\n[]\n---\n## x\ny"]:
        with pytest.raises(ValueError):
            procedures.parse_procedure(broken)


def test_chart_builders():
    days = fmt.fill_days({"2026-12-16": 2}, date(2026, 12, 15), date(2026, 12, 17))
    daily = charts.daily_figure(days)
    assert daily.layout.xaxis.type == "category" and daily.layout.height == 300
    assert list(daily.data[0].x) == ["15 Ara 2026", "16 Ara 2026", "17 Ara 2026"]
    week = charts.daily_figure(fmt.fill_days({}, date(2026, 12, 11), date(2026, 12, 17)))
    assert list(week.data[0].x)[0] == "11 Ara" and week.data[0].customdata[0] == "11 Ara 2026"
    items = charts.status_items(3, {"clarify": 1, "unanswered": 2})
    assert [label for label, _, _ in items] == ["Yanıtlandı", "Netleştirme istendi", "Kaynak bulunamadı"]
    assert charts.status_figure(items).data[0].hole == 0.7
    assert charts.bar_figure({"Kart": 4}).layout.bargap >= 0.9
    columns = charts.bar_figure({"Analiz": 1, "Operasyon": 2}, horizontal=False)
    assert list(columns.data[0].x) == ["Operasyon", "Analiz"]
    assert "Henüz veri yok" in charts.satisfaction_markup(0, 0)
    assert "n = 1 geri bildirim" in charts.satisfaction_markup(1, 0)
    assert "&lt;b&gt;" in charts.ranked_markup([("NB-101", "<b>x</b>", 2)])


def test_theme_and_profiles_stay_in_step():
    theme = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))["theme"]
    pairs = {"primaryColor": "primary", "backgroundColor": "background",
             "secondaryBackgroundColor": "surface", "textColor": "text", "borderColor": "border",
             "linkColor": "teal-text", "greenColor": "success", "orangeColor": "warning",
             "redColor": "error", "grayColor": "muted"}
    assert {option: theme[option] for option in pairs} == {o: PALETTE[t] for o, t in pairs.items()}
    assert theme["sidebar"]["backgroundColor"] == PALETTE["surface"]
    assert {name: department for name, (_, department) in PROFILES.items()} == {
        name: department for name, (_, department) in ROLES.items()}


@pytest.mark.parametrize("profile", ["service", "operations"])
def test_suggestions_and_library_questions_reach_their_procedure(tmp_path, monkeypatch, profile):
    monkeypatch.setenv("NOVA_MODELS", "0")
    client = TestClient(create_app(tmp_path))
    headers = {"X-API-Key": local_keys(tmp_path)[profile]}
    docs = client.get("/documents", headers=headers).json()
    cases = [(card["question"], card["document_id"]) for card in procedures.visible_suggestions(docs)]
    cases += [(procedures.question_about(doc), doc["document_id"]) for doc in docs]
    assert len(cases) == len(procedures.SUGGESTIONS) + len(docs)
    for question, expected in cases:
        reply = client.post("/ask", json={"question": question}, headers=headers).json()
        assert reply["status"] == "answered", question
        assert [source["document_id"] for source in reply["sources"]] == [expected], question


# ---------- Streamlit flows against a live local API ----------

def _free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.fixture(scope="module")
def live(tmp_path_factory):
    home = tmp_path_factory.mktemp("ui")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("NOVA_MODELS", "0")
        port = _free_port()
        server = uvicorn.Server(uvicorn.Config(create_app(home), host="127.0.0.1", port=port,
                                               log_level="warning"))
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        for _ in range(200):
            if server.started:
                break
            time.sleep(.05)
        url = f"http://127.0.0.1:{port}"
        patch.setenv("NOVA_URL", url)
        patch.setenv("NOVA_HOME", str(home))
        import services.api_client
        importlib.reload(services.api_client)  # The client reads its base URL at import time.
        yield {"keys": local_keys(home), "url": url}
        server.should_exit = True
        thread.join(5)


def signed_in(key=None):
    at = AppTest.from_file(str(FRONTEND / "app.py"), default_timeout=30).run()
    if key:
        next(w for w in at.text_input if w.label == "Erişim anahtarı").input(key)
        next(b for b in at.button if b.label == "Anahtarla giriş yap").click().run()
    else:
        at.button(key="demo_sign_in").click().run()
    assert not at.exception
    return at


def open_page(at, url_path):
    # AppTest.switch_page resolves file pages only. These pages are callables registered by
    # st.navigation, so select the registered URL path (AppTest internal, pinned Streamlit).
    at._page_hash = next(page for page, info in at._registered_pages.items()
                         if info.get("url_pathname") == url_path)
    at.run()
    assert not at.exception
    return at


def ask(at, question):
    at.chat_input(key="chat_input").set_value(question).run()
    assert not at.exception
    return at


def text_of(at):
    return " ".join([h.value for h in at.html] + [m.value for m in at.markdown] +
                    [c.value for c in at.caption])


def test_sign_in_suggestion_answer_and_feedback(live):
    at = AppTest.from_file(str(FRONTEND / "app.py"), default_timeout=30).run()
    assert "Kurum içi bilgi asistanına giriş" in text_of(at) and not at.page_link
    at.button(key="demo_sign_in").click().run()
    assert at.session_state["auth"].profile == "service"
    links = [link.value for link in at.page_link]
    assert {"Bilgi Asistanı", "Prosedürler", "Ayarlar"} <= set(links) and "Raporlar" not in links
    assert len([b for b in at.button if (b.key or "").startswith("suggest_")]) == 6

    at.button(key="suggest_NB-101").click().run()
    assert not at.exception
    turn = at.session_state["history"][0]
    assert [s["document_id"] for s in turn["result"]["sources"]] == ["NB-101"]
    assert not any((b.key or "").startswith("suggest_") for b in at.button)
    assert any("NB-101 · Kayıp kart bildirimi · v1" in e.label for e in at.expander)
    assert "1. Görüşme ekranında" in text_of(at)

    at.button_group(key=f"feedback_{turn['result']['interaction_id']}").set_value(1).run()
    assert not at.exception and at.session_state["history"][0]["rating"] == 1
    stats = httpx.get(live["url"] + "/metrics", headers={"X-API-Key": live["keys"]["reviewer"]},
                      trust_env=False).json()
    assert stats["positive"] >= 1


def test_rejected_question_is_neither_kept_nor_shown(live):
    at = ask(signed_in(), "Şifrem 1234")
    assert not at.session_state["history"]
    assert any("Soru gönderilmedi" in w.value for w in at.warning)
    assert "1234" not in text_of(at)


def test_switching_profile_clears_conversation_and_updates_navigation(live):
    at = ask(signed_in(), "Kartım çalındı")
    assert len(at.session_state["history"]) == 1
    at.button(key="sign_out").click().run()
    assert "auth" not in at.session_state and "history" not in at.session_state
    next(w for w in at.text_input if w.label == "Erişim anahtarı").input("x" * 40)
    next(b for b in at.button if b.label == "Anahtarla giriş yap").click().run()
    assert "auth" not in at.session_state
    assert any("Erişim anahtarı geçersiz." in e.value for e in at.error)
    next(w for w in at.text_input if w.label == "Erişim anahtarı").input(live["keys"]["reviewer"])
    next(b for b in at.button if b.label == "Anahtarla giriş yap").click().run()
    assert at.session_state["auth"].profile == "reviewer"
    assert "history" not in at.session_state or not at.session_state["history"]
    assert "Raporlar" in [link.value for link in at.page_link]


def test_reports_exist_only_for_the_reviewer(live):
    at = signed_in()
    assert "raporlar" not in {info.get("url_pathname") for info in at._registered_pages.values()}
    denied = httpx.get(live["url"] + "/metrics", headers={"X-API-Key": live["keys"]["service"]},
                       trust_env=False)
    assert denied.status_code == 403

    at = ask(signed_in(live["keys"]["reviewer"]), "Kayıp kart")
    open_page(at, "raporlar")
    page = text_of(at)
    for label in ["Toplam soru", "Yanıtlanan", "Yanıtsız", "Ortalama yanıt süresi",
                  "Kullanıcı memnuniyeti", "Geri bildirim sayısı", "Günlük soru sayısı"]:
        assert label in page
    assert len(at.get("plotly_chart")) >= 3
    at.button_group(key="dashboard_preset").set_value("Bugün").run()
    assert not at.exception and "Seçilen dönem tek gün içeriyor" in text_of(at)


@pytest.mark.parametrize(("profile", "visible"), [("service", 11), ("operations", 12)])
def test_library_lists_only_permitted_procedures(live, profile, visible):
    at = open_page(signed_in(None if profile == "service" else live["keys"][profile]), "prosedurler")
    cards = [b.key for b in at.button if (b.key or "").startswith("open_")]
    assert len(cards) == visible and "open_publish" not in cards
    assert ("NB-112" in text_of(at)) == (profile == "operations")
    at.text_input(key="library_query").input("kayip").run()
    assert [b.key for b in at.button if (b.key or "").startswith("open_")] == ["open_NB-101"]


def test_publisher_sees_publication_control(live):
    at = open_page(signed_in(live["keys"]["publisher"]), "prosedurler")
    assert any(b.key == "open_publish" for b in at.button)


def test_settings_never_show_the_key_and_clear_the_chat(live):
    at = open_page(ask(signed_in(), "Kayıp kart"), "ayarlar")
    page = text_of(at)
    assert live["keys"]["service"] not in page and "Gizli" in page and "Sözcük araması" in page
    at.button(key="settings_clear_chat").click().run()
    assert at.session_state["history"] == []
