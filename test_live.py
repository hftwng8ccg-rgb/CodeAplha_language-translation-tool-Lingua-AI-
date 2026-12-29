"""Real calls to Google Translate, no mocks. Run: python -m pytest -m live -s"""
import re
import pytest
from linguaai.translator import translate

pytestmark = pytest.mark.live
HOW = "எப்படி|நலமா|சௌக்கியமா|சுகமா"


@pytest.mark.parametrize("text,source,target,patterns", [
    ("Hello", "en", "ta", ["வணக்கம்|ஹலோ"]),
    ("Thank you", "en", "ta", ["நன்றி"]),
    ("நன்றி", "ta", "en", [r"\bthank"]),
    ("Good morning, how are you?", "en", "ta", ["காலை", HOW]),
    ("காலை வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?", "ta", "en", ["good morning", "how are you"]),
])
def test_live_translation(text, source, target, patterns):
    result = translate(text, source, target).text
    print(f"\n{text} -> {result}")
    for pattern in patterns:
        assert re.search(pattern, result, re.IGNORECASE), result


def test_live_french_auto_detect():
    result = translate("Bonjour, comment allez-vous aujourd'hui ?", "auto", "en")
    print(f"\n{result}")
    assert result.source == "fr"
    assert re.search(r"(hello|good \w+|hi)\b.*how are you.*today", result.text, re.IGNORECASE)


def test_live_multiline():
    result = translate("Thank you.\nHello.\n\nHow are you?", "en", "ta").text
    print(f"\n{result}")
    lines = result.split("\n")
    assert len(lines) == 4 and not lines[2].strip()
    assert "நன்றி" in lines[0]
    assert re.search("வணக்கம்|ஹலோ", lines[1]) and re.search(HOW, lines[3])
