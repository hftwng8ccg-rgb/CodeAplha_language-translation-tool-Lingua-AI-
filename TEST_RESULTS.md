# Test results (29 December 2026)

## Independent verification of the updated LinguaAI project

| Suite | Command | Result |
|---|---|---|
| Offline tests (mocked network) | `python -m pytest -q` | 16 passed, 7 live tests deselected |
| Live Google Translate tests | `python -m pytest -m live -s -q --tb=short` | 7 passed, 16 offline tests deselected |
| **Total** | | **23 passed, 0 failed** |

Live translations successfully checked: English–Tamil and Tamil–English, French automatic detection, and multiline text. The Streamlit interface was also exercised programmatically with real translations, language swapping, download control and Tamil text-to-speech generation; no application exceptions were observed.

The initial build sandbox could not resolve `translate.googleapis.com`; the live tests were subsequently rerun successfully in an internet-enabled environment. Browser layout, clipboard operation and audio playback were not visually/manually verified. The unofficial Google endpoint may change or be rate limited.
