"""Google Translate client (free, unofficial endpoint). No Streamlit code here, so it is easy to test."""
from dataclasses import dataclass
import requests

API_URL = "https://translate.googleapis.com/translate_a/single"
MAX_CHARS = 2000
AUTO = "auto"

LANGUAGES = {
    "en": "English", "ta": "Tamil", "hi": "Hindi", "fr": "French", "de": "German",
    "ja": "Japanese", "es": "Spanish", "it": "Italian", "pt": "Portuguese",
    "ru": "Russian", "zh-CN": "Chinese (Simplified)", "ko": "Korean", "ar": "Arabic",
    "bn": "Bengali", "te": "Telugu", "ml": "Malayalam", "kn": "Kannada",
    "mr": "Marathi", "gu": "Gujarati", "ur": "Urdu", "nl": "Dutch", "tr": "Turkish",
    "pl": "Polish", "vi": "Vietnamese",
}


class TranslationError(Exception):
    """An error whose message is safe to show to the user."""


@dataclass
class Translation:
    text: str
    source: str
    target: str


def normalise_code(code: str) -> str:
    base = code.split("-")[0].lower()
    return "zh-CN" if base == "zh" else base


def _request(text: str, source: str, target: str) -> tuple[str, str]:
    """Return (translation, source language reported by Google)."""
    params = {"client": "gtx", "sl": source, "tl": target, "dt": "t"}
    try:
        # POST keeps long text out of the URL; line breaks are preserved.
        response = requests.post(API_URL, params=params, data={"q": text}, timeout=15)
        if response.status_code in (403, 429):
            raise TranslationError("Google is limiting requests. Wait a while and try again.")
        if response.status_code == 400:
            raise TranslationError("This language or text is not supported.")
        response.raise_for_status()
        data = response.json()
        result = "".join(part[0] for part in data[0] if part[0])
        detected = data[2] if source == AUTO else source
    except requests.Timeout:
        raise TranslationError("The translation service timed out. Please try again.")
    except requests.ConnectionError:
        raise TranslationError("No connection. Check your internet and try again.")
    except requests.RequestException:
        raise TranslationError("The translation service returned an error. Try again later.")
    except (ValueError, TypeError, KeyError, IndexError):
        raise TranslationError("The translation service sent an unreadable response.")
    if not result.strip():
        raise TranslationError("Translation failed: no result returned.")
    return result, normalise_code(detected) if isinstance(detected, str) else AUTO


def translate(text: str, source: str, target: str) -> Translation:
    """Validate, translate line by line (keeping blank lines) and return the result."""
    if not text or not text.strip():
        raise TranslationError("Enter some text to translate.")
    if len(text) > MAX_CHARS:
        raise TranslationError(f"Text is too long. The limit is {MAX_CHARS} characters.")
    if target not in LANGUAGES or source not in {AUTO, *LANGUAGES}:
        raise TranslationError("Choose a supported language.")
    if source == target:
        raise TranslationError("Source and target languages must be different.")
    result, detected = _request(text, source, target)
    if detected == target:
        raise TranslationError("The text is already in the target language. Choose another.")
    return Translation(result, detected, target)
