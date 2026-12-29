# Test results (29 December 2026, Linux build sandbox)
- Offline suite (`python -m pytest`): 16 passed, 7 live tests deselected.
- Live suite (`python -m pytest -m live`): 7 failed. The sandbox could not resolve translate.googleapis.com, so no translation was received.
- Live translation accuracy is therefore NOT yet verified. Run `python -m pytest -m live -s` with internet access and record the output here.
