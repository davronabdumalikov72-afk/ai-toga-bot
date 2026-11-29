from content import text_of, to_gemini_parts, to_openai
from gemini import build_payload

IMG = [{"type": "text", "text": "bu nima?"}, {"type": "image", "mime": "image/png", "data": "QUJD"}]


def test_text_of():
    assert text_of("salom") == "salom"
    assert text_of(IMG) == "bu nima?"


def test_to_openai_image_data_url():
    out = to_openai([{"role": "user", "content": IMG}, {"role": "assistant", "content": "x"}])
    assert out[0]["content"][1]["image_url"]["url"] == "data:image/png;base64,QUJD"
    assert out[1]["content"] == "x"


def test_to_gemini_parts():
    parts = to_gemini_parts(IMG)
    assert parts[0] == {"text": "bu nima?"}
    assert parts[1] == {"inlineData": {"mimeType": "image/png", "data": "QUJD"}}


def test_build_payload_with_image():
    p = build_payload([{"role": "system", "content": "s"}, {"role": "user", "content": IMG}])
    assert p["contents"][0]["parts"][1]["inlineData"]["data"] == "QUJD"
    assert p["systemInstruction"]["parts"] == [{"text": "s"}]
