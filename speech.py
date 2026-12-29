"""Text-to-speech with gTTS (free, needs internet)."""
from io import BytesIO
from gtts import gTTS
from gtts.lang import tts_langs


def synthesize(text: str, language: str) -> bytes:
    """Return MP3 bytes. Raises ValueError or gTTSError on failure."""
    if language not in tts_langs():
        raise ValueError("Speech is not available for this language.")
    audio = BytesIO()
    gTTS(text=text, lang=language).write_to_fp(audio)
    return audio.getvalue()
