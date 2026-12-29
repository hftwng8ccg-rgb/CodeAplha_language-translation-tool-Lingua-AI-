"""Offline tests. The network is mocked here only; the app always calls the real API."""
from unittest.mock import Mock, patch
import pytest
import requests
from streamlit.testing.v1 import AppTest
from linguaai.translator import Translation, TranslationError, translate

POST = "linguaai.translator.requests.post"


def reply(text, detected="en"):
    data = [[[text, "original"]], None, detected]
    return Mock(status_code=200, json=Mock(return_value=data))


@pytest.mark.parametrize("source,target", [("en", "ta"), ("ta", "en")])
def test_language_pair(source, target):
    with patch(POST, return_value=reply("ok")) as post:
        assert translate("hello", source, target).text == "ok"
    assert (post.call_args.kwargs["params"]["sl"], post.call_args.kwargs["params"]["tl"]) == (source, target)


def test_auto_detect():
    with patch(POST, return_value=reply("Hello", detected="ta")):
        assert translate("வணக்கம்", "auto", "en").source == "ta"


def test_multiline_is_sent_and_returned_intact():
    with patch(POST, return_value=reply("A\n\nB")) as post:
        assert translate("one\n\ntwo", "en", "fr").text == "A\n\nB"
    assert post.call_args.kwargs["data"] == {"q": "one\n\ntwo"}


@pytest.mark.parametrize("text", ["", "  \n ", "a" * 2001])
def test_invalid_input(text):
    with patch(POST) as post, pytest.raises(TranslationError):
        translate(text, "en", "ta")
    post.assert_not_called()


@pytest.mark.parametrize("failure", [
    {"side_effect": requests.ConnectionError}, {"side_effect": requests.Timeout},
    {"return_value": Mock(status_code=429)}, {"return_value": Mock(status_code=403)},
    {"return_value": Mock(status_code=400)}, {"return_value": reply("")},
    {"return_value": Mock(status_code=200, json=Mock(side_effect=ValueError))},
])
def test_failures(failure):
    with patch(POST, **failure), pytest.raises(TranslationError):
        translate("hello", "en", "ta")


def app():
    return AppTest.from_file("../app.py", default_timeout=30).run()


def test_ui_empty_input():
    at = app()
    at.button(key="translate").click().run()
    assert "Enter some text" in at.error[0].value


def test_ui_translate_swap_download_clear():
    at = app()
    at.selectbox(key="source").set_value("en")
    at.text_area(key="text").input("hello")
    with patch(POST, return_value=reply("வணக்கம்")):
        at.button(key="translate").click().run()
    assert at.code[0].value == "வணக்கம்"
    assert len(at.get("download_button")) == 1
    at.button(key="swap").click().run()
    assert (at.session_state.source, at.session_state.target) == ("ta", "en")
    assert at.session_state.text == "வணக்கம்"
    at.button(key="clear").click().run()
    assert at.session_state.text == "" and len(at.session_state.history) == 1
    at.button(key="reset").click().run()
    assert at.session_state.history == [] and not at.exception
