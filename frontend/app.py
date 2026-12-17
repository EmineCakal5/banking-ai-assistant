"""Turkish demo client. All document visibility is decided by the API."""

import json
import os
from pathlib import Path

import httpx
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
BASE = os.getenv("NOVA_URL", "http://127.0.0.1:8000")
STATE = Path(os.getenv("NOVA_HOME", ROOT / ".runtime"))

st.set_page_config(page_title="NovaBank · Bilgi Asistanı", page_icon="📘", layout="centered")
st.markdown("""
<style>
.block-container {max-width: 960px; padding-top: 3rem}
.mark {display:flex; align-items:center; gap:10px; font-size:22px;
 font-weight:750; letter-spacing:-.6px; margin-bottom:24px}
.mark span {background:#0a7567;color:white;padding:4px 12px;border-radius:10px}
.intro {background:linear-gradient(115deg,#102d40,#095955); border-radius:18px;
 padding:26px 30px; color:white; margin:0 0 18px}
.intro small {font-size:12px;letter-spacing:1.5px;color:#a6e8d7;font-weight:700}
.intro h1 {color:white;font-size:30px;letter-spacing:-.7px;padding:10px 0}
.intro p {color:#ddf5ee;font-size:15px;margin:0}
[data-testid="stMetric"] {border:1px solid #8aa6aa50;border-radius:14px;padding:15px}
</style>
""", unsafe_allow_html=True)


def clear_session():
    st.session_state.pop("history", None)
    st.session_state.pop("notice", None)


with st.sidebar:
    st.markdown('<div class="mark"><span>N</span>NovaBank</div>', unsafe_allow_html=True)
    page = st.radio("Çalışma alanı", ["Bilgi asistanı", "Prosedürler", "Raporlar"])
    st.divider()
    supplied = st.text_input("Demo erişim anahtarı", type="password", on_change=clear_session,
                             help="Boş bırakırsanız yerel Müşteri Hizmetleri profili kullanılır.")
    st.caption("Özel anahtar" if supplied else "Müşteri Hizmetleri · Demo")
    st.button("Sohbeti temizle", on_click=clear_session, width="stretch")
    st.caption("Kurgusal eğitim ortamı. Gerçek müşteri verisi girmeyin.")

try:
    key = supplied or json.loads((STATE / "keys.json").read_text(encoding="utf-8"))["service"]
except (OSError, KeyError, ValueError):
    st.error("API hazır değil. Önce NovaBank hizmetini başlatın.")
    st.stop()


def api(route, method="GET", body=None):
    try:
        response = httpx.request(method, BASE + route, headers={"X-API-Key": key},
                                 json=body, timeout=35, trust_env=False)
    except (httpx.HTTPError, UnicodeError):
        st.error("Yerel hizmete bağlanılamadı. Bağlantıyı ve anahtarı kontrol edin.")
        st.stop()
    if response.is_error:
        messages = {401: "Anahtar geçersiz.", 403: "Bu alan için ek yetki gerekiyor.",
                    409: "Sürüm değişti. Yenileyip yeniden deneyin.",
                    422: "Girdiyi kontrol edin. Kişisel veri veya şifre paylaşmayın."}
        st.warning(messages.get(response.status_code, "İşlem tamamlanamadı."))
        st.stop()
    return response.json()


def chat():
    st.markdown("""<div class="intro"><small>NOVABANK &nbsp; / &nbsp; BİLGİ ASİSTANI</small>
<h1>Hangi prosedürü arıyorsunuz?</h1>
<p>Durumu anlatın. İlgili adımları ve geçerli kaynağı birlikte inceleyin.</p></div>""",
                unsafe_allow_html=True)
    history = st.session_state.setdefault("history", [])
    prompt = None
    if not history:
        st.caption("ÖRNEK SORULAR")
        examples = {"Kayıp kart": "Müşteri kartını kaybetmiş. Hangi prosedürü uygulamalıyım?",
                    "Bekleyen EFT": "EFT beklemede. Nasıl inceleyebilirim?",
                    "Mobil şifre": "Müşteri mobil şifresini unutmuş. Ne yapmalıyım?"}
        for column, (label, example) in zip(st.columns(3), examples.items()):
            if column.button(label, width="stretch"):
                prompt = example
    prompt = st.chat_input("Örneğin, kart teslimatı geciktiğinde ne yapmalıyım?", max_chars=500) or prompt
    if prompt:
        with st.spinner("Uygun kaynaklar inceleniyor…"):
            result = api("/ask", "POST", {"question": prompt})
        history.append((prompt, result))
    for question, result in history[-10:]:
        with st.chat_message("user"):
            st.text(question)
        with st.chat_message("assistant"):
            st.text(result["answer"])
            for source in result["sources"]:
                label = f"{source['document_id']} · {source['title']} · v{source['version']}"
                with st.expander(label):
                    st.caption(source["section"])
                    st.text(source["text"])
            mode = {"lexical": "Sözcük araması", "e5+smol": "Yerel model",
                    "e5": "Anlamsal sıralama"}.get(result["mode"], "Yedek arama")
            st.caption(f"{mode} · {result['response_ms']:.0f} ms · {len(result['sources'])} kaynak")
            interaction = result["interaction_id"]
            a, b, _ = st.columns([2, 2, 3])
            for col, rating, label in [(a, 1, "Faydalı"), (b, -1, "Yetersiz")]:
                if col.button(label, key=interaction+label, width="stretch"):
                    api(f"/feedback/{interaction}", "PUT", {"rating": rating})
                    st.toast("Geri bildiriminiz kaydedildi.")


def documents():
    st.title("Prosedürler")
    items = api("/documents")
    search = st.text_input("Başlık veya belge numarası ara")
    for item in items:
        heading = f"{item['document_id']} · {item['title']} · v{item['version']}"
        if search.casefold() in heading.casefold():
            with st.expander(heading):
                st.caption(f"{item['section']} · Yürürlük {item['effective_date']}")
                st.text(item["text"])
    with st.expander("Yeni sürüm yayımla · Yayın yetkisi gerekir"):
        st.caption("Sadece kurgusal ve gözden geçirilmiş Markdown prosedürü yükleyin.")
        upload = st.file_uploader("Prosedür", type=["md"])
        if upload and st.button("Yayımla"):
            try:
                _, meta, content = upload.getvalue().decode("utf-8-sig").split("---", 2)
                doc = json.loads(meta)
                section, passage = content.split("## ", 1)[1].split("\n", 1)
                if section.strip() != doc["section"]:
                    raise ValueError
                doc["text"] = passage.strip()
            except (ValueError, IndexError, KeyError, TypeError):
                st.error("Geçersiz belge biçimi.")
                return
            api("/documents", "POST", doc)
            clear_session()
            st.rerun()


def dashboard():
    st.title("Kullanım raporu")
    stats = api("/metrics")
    st.caption("Yerel demo verileri · Kullanıcı kabul testi veya pilot sonucu değildir.")
    if not stats["total"]:
        st.info("Henüz soru kaydedilmedi.")
        return
    cols = st.columns(3)
    for col, title, metric in zip(cols, ["Soru", "Yanıtlanan", "Yanıtsız"],
                                  ["total", "answered", "unanswered"]):
        col.metric(title, stats[metric])
    a, b, c = st.columns(3)
    a.metric("Ortalama süre", f"{stats['mean_ms']:.0f} ms")
    b.metric("Memnuniyet", "—" if stats["satisfaction"] is None else f"%{stats['satisfaction']}")
    c.metric("Olumlu / olumsuz", f"{stats['positive']} / {stats['negative']}")
    charts = [("Günlük sorular", stats["daily"]), ("Kategoriler", api("/analytics/categories")),
              ("Departmanlar", stats["departments"]), ("Ortak kaynaklar", stats["documents"])]
    for label, values in charts:
        if values:
            figure = go.Figure(go.Bar(x=list(values), y=list(values.values()), marker_color="#098573"))
            figure.update_layout(title=label, height=280, margin=dict(t=45,b=10,r=10,l=10))
            st.plotly_chart(figure, width="stretch", key=label)


{"Bilgi asistanı": chat, "Prosedürler": documents, "Raporlar": dashboard}[page]()
