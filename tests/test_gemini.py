import pytest

from gemini import ask_gemini, build_payload, parse_answer


def test_system_goes_to_system_instruction():
    p = build_payload([
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "yo"},
    ])
    assert p["systemInstruction"]["parts"][0]["text"] == "sys"
    assert [c["role"] for c in p["contents"]] == ["user", "model"]


def test_parse_answer_ok():
    data = {"candidates": [{"content": {"parts": [{"text": "a"}, {"text": "b"}]}}]}
    assert parse_answer(data) == "ab"


def test_parse_answer_blocked():
    with pytest.raises(ValueError):
        parse_answer({"promptFeedback": {"blockReason": "SAFETY"}})


def test_parse_answer_empty():
    with pytest.raises(ValueError):
        parse_answer({"candidates": [{"content": {"parts": []}}]})


def test_key_in_header_not_url():
    calls = {}

    class Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}

    class Session:
        def post(self, url, **kw):
            calls["url"], calls["kw"] = url, kw
            return Resp()

    assert ask_gemini([{"role": "user", "content": "x"}], "SECRET", session=Session()) == "ok"
    assert "SECRET" not in calls["url"]
    assert calls["kw"]["headers"]["x-goog-api-key"] == "SECRET"
