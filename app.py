"""PART: WAN IMRAN. ADATBOT chat screen. Run with: streamlit run app.py"""
import streamlit as st

import rupa
from adatbot import AdatBot
from adatbot.engine import TOPICS

st.set_page_config(page_title="ADATBOT", page_icon="🪁", layout="centered")

UI = {
    "en": {"tagline": "Ask about Malaysian customs and etiquette, in English or Malay.",
           "input": "Type your question", "sources": "Source", "checked": "checked",
           "related": "Not what you meant? Try:", "topics": "Topics", "pick": "Choose a topic",
           "ask": "Questions you can ask", "clear": "Clear chat", "lang": "Reply language",
           "trace": "Show how the bot decided", "trace_title": "How the bot decided",
           "limits": "General information only. Customs differ by family, state and community. This is not a religious ruling or legal advice."},
    "ms": {"tagline": "Tanya tentang adat dan adab di Malaysia, dalam bahasa Melayu atau Inggeris.",
           "input": "Taip soalan anda", "sources": "Sumber", "checked": "disemak",
           "related": "Bukan ini maksud anda? Cuba:", "topics": "Topik", "pick": "Pilih topik",
           "ask": "Soalan yang boleh ditanya", "clear": "Kosongkan perbualan", "lang": "Bahasa jawapan",
           "trace": "Tunjuk cara bot membuat keputusan", "trace_title": "Cara bot membuat keputusan",
           "limits": "Maklumat umum sahaja. Adat berbeza mengikut keluarga, negeri dan kaum. Ini bukan hukum agama atau nasihat undang-undang."},
}

WELCOME = """**Selamat datang ke ADATBOT!** Tanya saya tentang adat, adab dan pantang larang di Malaysia.

**Welcome to ADATBOT!** Ask me about customs, manners and taboos in Malaysia."""
# First questions on the empty screen: entry id and the language shown when the reply language is Auto.
STARTERS = [("taboos_04", "ms"), ("dress_05", "en"), ("festivals_02", "ms"), ("worship_02", "en")]


@st.cache_resource
def load_bot():
    return AdatBot()


bot = load_bot()
st.html(rupa.CSS)
state = st.session_state
state.setdefault("messages", [])
state.setdefault("pending", None)    # entry ids offered as A and B in the last turn
state.setdefault("queued", None)     # question or entry chosen with a button


def ask(text, entry_id=None):
    state.queued = (text, entry_id)


def handle(text, entry_id, forced):
    state.messages.append({"role": "user", "text": text})
    if entry_id:
        lang = forced or next((m["reply"].lang for m in reversed(state.messages) if m["role"] == "bot"), "en")
        if text == bot.by_id[entry_id]["question_ms"]:
            lang = forced or "ms"
        reply = bot.answer(entry_id, lang, {"step": "picked from a button"})
    else:
        reply = bot.reply(text, pending=state.pending, lang=forced)
    state.pending = [e["id"] for e in reply.options] if reply.kind == "clarify" else None
    state.messages.append({"role": "bot", "reply": reply})


with st.sidebar:
    choice = st.radio("Reply language / Bahasa jawapan", ["Auto", "English", "Bahasa Melayu"], key="lang")
    forced = {"Auto": None, "English": "en", "Bahasa Melayu": "ms"}[choice]
    last = next((m["reply"].lang for m in reversed(state.messages) if m["role"] == "bot"), "en")
    ui_lang = forced or last
    ui = UI[ui_lang]
    col = 0 if ui_lang == "en" else 1
    topic = st.selectbox(ui["pick"], list(TOPICS), format_func=lambda t: TOPICS[t][col])
    st.caption(ui["ask"])
    for entry in [e for e in bot.entries if e["topic"] == topic][:5]:
        q = entry[f"question_{ui_lang}"]
        st.button(q, key=f"side_{entry['id']}", on_click=ask, args=(q, entry["id"]), width="stretch")
    st.divider()
    show_trace = st.toggle(ui["trace"], key="trace")
    if st.button(ui["clear"], width="stretch"):
        state.messages, state.pending, state.queued = [], None, None
        st.rerun()

st.html(rupa.banner(ui["tagline"]))

typed = st.chat_input(ui["input"], key="question")
if typed:
    state.queued = (typed, None)
if state.queued:
    text, entry_id = state.queued
    state.queued = None
    handle(text, entry_id, forced)
    if state.messages[-1]["reply"].lang != ui_lang:
        st.rerun()  # redraw the labels in the new language

welcome = st.empty()  # keeps its place, so the buttons disappear at once after the first question
if not state.messages:
    with welcome.container().chat_message("assistant", avatar=rupa.BOT_AVATAR):
        st.write(WELCOME)
        st.caption("Cuba tanya / Try asking")
        columns = st.columns(2)
        for i, (entry_id, lang) in enumerate(STARTERS):
            q = bot.by_id[entry_id][f"question_{forced or lang}"]
            columns[i % 2].button(q, key=f"start_{entry_id}", on_click=ask, args=(q, entry_id), width="stretch")

for n, message in enumerate(state.messages):
    if message["role"] == "user":
        with st.chat_message("user", avatar=":material/person:"):
            st.write(message["text"])
        continue
    reply = message["reply"]
    words = UI[reply.lang]
    newest = n == len(state.messages) - 1
    with st.chat_message("assistant", avatar=rupa.BOT_AVATAR):
        st.write(reply.text)
        for s in reply.sources:
            st.caption(f"{words['sources']}: [{s['title']}]({s['url']}) ({words['checked']} {s['date_checked']})")
        for letter, option in zip("AB", reply.options):
            q = option[f"question_{reply.lang}"]
            if newest:
                st.button(f"{letter}. {q}", key=f"opt_{n}_{letter}", on_click=ask, args=(q, option["id"]))
            else:
                st.write(f"{letter}. {q}")
        matches = reply.trace.get("top_matches", [])
        if newest and reply.kind in ("answer", "fallback") and matches:
            answered = reply.entry["id"] if reply.entry else None
            related = [m for m in matches if m["id"] != answered and m["score"] >= 0.15][:2]
            if related:
                st.caption(words["related"])
                for m in related:
                    st.button(m["question"], key=f"rel_{n}_{m['id']}", on_click=ask, args=(m["question"], m["id"]))
        if show_trace and reply.trace:
            with st.expander(words["trace_title"], expanded=newest):
                t = reply.trace
                st.write(f"**Step:** {t['step']}")
                if matches:
                    st.write(f"**Tokens:** {' · '.join(t['tokens'])}")
                    st.write(f"**Index terms:** {' · '.join(t['index_terms']) or '(none)'}")
                    st.dataframe(matches, hide_index=True)
                    st.write(f"**Decision:** {reply.kind} (threshold {t['threshold']}, margin {t['margin']})")

st.html(f'<p class="limits">{ui["limits"]}</p>')
