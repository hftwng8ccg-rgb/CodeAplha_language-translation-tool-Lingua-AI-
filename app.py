"""LinguaAI: Streamlit user interface."""
from datetime import datetime
import streamlit as st

from linguaai.speech import synthesize
from linguaai.translator import AUTO, LANGUAGES, MAX_CHARS, TranslationError, translate

st.set_page_config(page_title="LinguaAI", page_icon="🌐", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1150px; padding-top: 3rem;}
.brand {background: #172554; color: #fff; border-radius: 18px; padding: 1.6rem 2rem; margin-bottom: 1rem;}
.brand h1 {color: #fff; font-size: clamp(1.5rem, 4vw, 2.3rem); margin: 0; padding: 0;}
.brand p {color: #bfdbfe; margin: .4rem 0 0;}
textarea {font-size: 1.1rem !important; line-height: 1.6 !important;}
.stButton button, .stDownloadButton button {border-radius: 10px; min-height: 2.7rem;}
</style>
<div class="brand"><h1>🌐 LinguaAI — Intelligent Language Translator</h1>
<p>Translate between 24 languages, listen to the result and save it.</p></div>""",
            unsafe_allow_html=True)

DEFAULTS = {"source": AUTO, "target": "ta", "text": "", "result": None,
            "audio": None, "error": "", "history": []}
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)
state = st.session_state


def name(code):
    return "✨ Detect language" if code == AUTO else LANGUAGES.get(code, "Unknown")


def forget_result():
    state.result, state.audio, state.error = None, None, ""


def swap():
    result = state.result
    source = state.source
    if source == AUTO:
        source = result.source if result else AUTO
    if source not in LANGUAGES:
        state.error = "Translate first, or pick a source language, before swapping."
        return
    state.source, state.target = state.target, source
    if result:
        state.text = result.text[:MAX_CHARS]
    forget_result()


def clear():
    state.text = ""
    forget_result()


def reset():
    for key, value in DEFAULTS.items():
        state[key] = [] if key == "history" else value


left, middle, right = st.columns([5, 1, 5], vertical_alignment="bottom")
left.selectbox("From", [AUTO, *LANGUAGES], format_func=name, key="source", on_change=forget_result)
middle.button("⇄", key="swap", on_click=swap, help="Swap languages", use_container_width=True)
right.selectbox("To", list(LANGUAGES), format_func=name, key="target", on_change=forget_result)

input_col, output_col = st.columns(2, gap="large")
with input_col:
    st.text_area("Your text", key="text", height=260, max_chars=MAX_CHARS,
                 placeholder="Type or paste text here…", on_change=forget_result)
    st.caption(f"{len(state.text)} / {MAX_CHARS} characters, {len(state.text.split())} words "
               "(updates on Ctrl+Enter or when you click outside)")
    go, wipe, restart = st.columns([2, 1, 1])
    clicked = go.button("🚀 Translate", key="translate", type="primary", use_container_width=True)
    wipe.button("🧹 Clear", key="clear", on_click=clear, use_container_width=True)
    restart.button("♻️ Reset", key="reset", on_click=reset, use_container_width=True,
                   help="Clear everything, including history")

if clicked:
    forget_result()
    try:
        with st.spinner("Translating…"):
            state.result = translate(state.text, state.source, state.target)
        state.history.insert(0, {"time": datetime.now().strftime("%H:%M"),
                                 "original": state.text, "result": state.result})
        del state.history[20:]
    except TranslationError as exc:
        state.error = str(exc)
    except Exception:
        state.error = "Something unexpected went wrong. Please try again."

with output_col:
    result = state.result
    st.markdown(f"**Translation in {name(state.target)}**")
    if state.error:
        st.error(state.error)
    if result:
        if state.source == AUTO and result.source in LANGUAGES:
            st.caption(f"Detected language: {name(result.source)}")
        st.code(result.text, language=None, wrap_lines=True, height=260)
        st.caption("Use the icon at the top right of the box to copy.")
        listen, save = st.columns(2)
        if listen.button("🔊 Listen", key="listen", use_container_width=True):
            try:
                with st.spinner("Creating audio…"):
                    state.audio = synthesize(result.text, result.target)
            except Exception:
                st.warning("Audio is unavailable for this language or connection.")
        save.download_button("⬇️ Download TXT", result.text.encode("utf-8-sig"),
                             "translation.txt", "text/plain", use_container_width=True)
        if state.audio:
            st.audio(state.audio, format="audio/mp3")
    elif not state.error:
        st.info("Your translation will appear here.")

with st.expander(f"🕘 Session history ({len(state.history)})"):
    if not state.history:
        st.write("Translations you make will be listed here.")
    for item in state.history:
        r = item["result"]
        st.caption(f"{item['time']}, {name(r.source) if r.source in LANGUAGES else 'Auto'} to {name(r.target)}")
        a, b = st.columns(2)
        a.text(item["original"])
        b.text(r.text)

st.caption("Text is sent to Google for translation and audio. Do not enter confidential information.")
