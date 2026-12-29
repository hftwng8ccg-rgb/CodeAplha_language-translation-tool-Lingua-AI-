# 🌐 LinguaAI — Intelligent Language Translator
A Streamlit translation app using Google Translate through its free, unofficial web endpoint. No API key or paid account is needed.

## Features
24 languages, automatic source detection, side-by-side panels, swap, copy, text-to-speech, TXT download, character and word counter, session history (last 20), clear, reset, loading indicators and friendly error messages.

## Run on Windows (VS Code)
Needs Python 3.10 or newer and internet access. Open this folder in VS Code, open a terminal and run:

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m streamlit run app.py

Open http://localhost:8501. Stop with Ctrl+C. On macOS or Linux, use `python3` and `.venv/bin/python`.

## Usage
Choose the languages, type text, click outside the box (or press Ctrl+Enter), then click Translate. Copy with the icon on the result box, or use Listen and Download TXT.

## Tests

    .venv\Scripts\python -m pytest

These tests are offline and mock the network. To check real translations (internet required):

    .venv\Scripts\python -m pytest -m live -s

The printed output shows each translation. A valid rewording can fail a pattern check, so read any failure before judging it. The app itself never returns simulated translations.

## Architecture
    app.py                   UI and session state
    linguaai/translator.py   validation, API calls, errors
    linguaai/speech.py       gTTS audio
    tests/test_app.py        offline logic and UI tests
    tests/test_live.py       real translation checks
    .streamlit/config.toml   theme

Flow: input → validate → one Google Translate request → display.

## Limitations
- The endpoint (`translate.googleapis.com`, `client=gtx`) is undocumented and unsupported. Google can change, throttle or block it at any time, and publishes no quota for it.
- For production use, switch to the official Google Cloud Translation API (needs an account and key).
- The app caps input at 2,000 characters. Automatic detection can be wrong on very short or mixed-language text.
- gTTS is an unofficial client of Google's speech service. It may be rate limited and does not speak every language.
- Text is sent to third parties. Do not enter confidential data.
- History is lost when the browser session ends.

## Manual demo checklist
- [ ] English → Tamil and Tamil → English
- [ ] Detect language with French text
- [ ] Multiline text
- [ ] Swap, copy, listen, download
- [ ] Disconnect the internet and click Translate
- [ ] Narrow the browser to phone width
