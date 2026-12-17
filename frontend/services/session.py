"""Signed-in profile and per-session caches.

Everything here lives in st.session_state, never in st.cache_data, so permitted content
cannot leak between browser sessions. Signing in or out clears the whole session.
"""

import time
from dataclasses import dataclass

import streamlit as st

from services import api_client

# Display labels for the demo profiles defined in backend/db.py ROLES.
# The API remains the only authority; tests/test_frontend.py keeps both in step.
PROFILES = {
    "service": ("Çalışan", "Müşteri Hizmetleri"),
    "operations": ("Çalışan", "Operasyon"),
    "reviewer": ("Raporlama İnceleyicisi", "Analiz"),
    "publisher": ("İçerik Yayıncısı", "Doküman Yönetimi"),
}
DEFAULT_PROFILE = "service"
MAX_TURNS = 20
CACHE_SECONDS = 30


@dataclass(frozen=True)
class Session:
    profile: str
    key: str
    personal: bool

    @property
    def role(self):
        return PROFILES[self.profile][0]

    @property
    def department(self):
        return PROFILES[self.profile][1]

    @property
    def can_review(self):
        return self.profile == "reviewer"

    @property
    def can_publish(self):
        return self.profile == "publisher"


def current():
    return st.session_state.get("auth")


def sign_in(key=None):
    """Resolve the profile, confirm the API accepts the key, then start a clean session."""
    keys = api_client.local_keys()
    personal = bool(key)
    key = key or keys[DEFAULT_PROFILE]
    profile = api_client.profile_for(key, keys)
    if profile not in PROFILES:
        raise api_client.ApiError(401, api_client.MESSAGES[401])
    documents = api_client.call(key, "/documents")
    st.session_state.clear()
    st.session_state["auth"] = Session(profile, key, personal)
    st.session_state["documents"] = documents


def sign_out():
    st.session_state.clear()


def api(route, method="GET", body=None, params=None):
    return api_client.call(current().key, route, method, body, params)


def cached(route, params=None):
    """Short-lived per-session cache for read-only report calls."""
    store = st.session_state.setdefault("api_cache", {})
    entry = (route, tuple(sorted((params or {}).items())))
    hit = store.get(entry)
    if hit and time.monotonic() - hit[0] < CACHE_SECONDS:
        return hit[1]
    data = api(route, params=params)
    store[entry] = (time.monotonic(), data)
    return data


def clear_cache():
    st.session_state.pop("api_cache", None)
    st.session_state.pop("health", None)


def documents():
    if "documents" not in st.session_state:
        st.session_state["documents"] = api("/documents")
    return st.session_state["documents"]


def documents_by_id():
    return {doc["document_id"]: doc for doc in documents()}


def refresh_documents():
    st.session_state.pop("documents", None)


def connected():
    checked = st.session_state.get("health")
    if not checked or time.monotonic() - checked[0] > CACHE_SECONDS:
        checked = (time.monotonic(), api_client.healthy())
        st.session_state["health"] = checked
    return checked[1]


def history():
    return st.session_state.setdefault("history", [])


def remember(question, result):
    turns = history()
    turns.append({"question": question, "result": result, "rating": None})
    del turns[:-MAX_TURNS]
    st.session_state["last_mode"] = result["mode"]


def new_chat():
    st.session_state["history"] = []
    st.session_state.pop("pending_prompt", None)
    for key in [k for k in st.session_state if str(k).startswith("feedback_")]:
        del st.session_state[key]


def ask_later(question):
    """Queue a question for the assistant page (suggestion cards, library buttons)."""
    st.session_state["pending_prompt"] = question


def page(name):
    return st.session_state["pages"][name]
