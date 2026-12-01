import pytest

from claude import ask_claude, build_request, parse_answer

IMG = [{"type": "text", "text": "bu nima?"}, {"type": "image", "mime": "image/png", "data": "QUJD"}]
PDF = [{"type": "document", "mime": "application/pdf", "data": "UERG"}, {"type": "text", "text": "xulosa"}]


def test_system_is_top_level_and_blocks_converted():
    r = build_request([
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "salom"},
        {"role": "assistant", "content": "ha"},
        {"role": "user", "content": IMG},
    ])
    assert r["system"] == "sys"
    assert [m["role"] for m in r["messages"]] == ["user", "assistant", "user"]
    img = r["messages"][2]["content"][1]
    assert img == {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "QUJD"}}


def test_pdf_document_block():
    r = build_request([{"role": "user", "content": PDF}])
    doc = r["messages"][0]["content"][0]
    assert doc["type"] == "document"
    assert doc["source"]["media_type"] == "application/pdf"


def test_leading_assistant_dropped():
    r = build_request([
        {"role": "assistant", "content": "eski"},
        {"role": "user", "content": "yangi"},
    ])
    assert [m["role"] for m in r["messages"]] == ["user"]


def test_unknown_part_rejected():
    with pytest.raises(ValueError):
        build_request([{"role": "user", "content": [{"type": "video"}]}])


def test_parse_answer():
    assert parse_answer({"content": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]}) == "ab"
    with pytest.raises(ValueError):
        parse_answer({"content": [], "stop_reason": "refusal"})


def test_key_in_header_and_request_shape():
    calls = {}

    class Resp:
        ok = True

        def raise_for_status(self):
            pass

        def json(self):
            return {"content": [{"type": "text", "text": "ok"}]}

    class Session:
        def post(self, url, **kw):
            calls["url"], calls["kw"] = url, kw
            return Resp()

    out = ask_claude([{"role": "user", "content": "x"}], "SECRET", session=Session())
    assert out == "ok"
    assert "SECRET" not in calls["url"]
    assert calls["kw"]["headers"]["x-api-key"] == "SECRET"
    assert calls["kw"]["json"]["max_tokens"] > 0


def test_api_error_carries_status_and_message():
    from claude import ClaudeError

    class Resp:
        ok = False
        status_code = 401

        def json(self):
            return {"error": {"type": "authentication_error", "message": "invalid x-api-key"}}

    class Session:
        def post(self, url, **kw):
            return Resp()

    with pytest.raises(ClaudeError) as e:
        ask_claude([{"role": "user", "content": "x"}], "BAD", session=Session())
    assert e.value.status == 401
    assert "invalid x-api-key" in str(e.value)
