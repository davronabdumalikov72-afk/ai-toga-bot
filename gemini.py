"""Gemini REST klienti. API kaliti URL'da emas, sarlavhada yuboriladi."""
import requests

from content import to_gemini_parts

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    "models/{model}:generateContent"
)


def build_payload(messages: list[dict]) -> dict:
    """OpenAI uslubidagi xabarlarni Gemini formatiga o'tkazadi.

    `system` xabari `systemInstruction` ga ketadi (avval u "model" roli
    bilan noto'g'ri yuborilardi).
    """
    system_parts = []
    contents = []
    for msg in messages:
        if msg["role"] == "system":
            system_parts.extend(to_gemini_parts(msg["content"]))
            continue
        role = "user" if msg["role"] == "user" else "model"
        contents.append({"role": role, "parts": to_gemini_parts(msg["content"])})

    payload = {"contents": contents}
    if system_parts:
        payload["systemInstruction"] = {"parts": system_parts}
    return payload


def parse_answer(data: dict) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        reason = (data.get("promptFeedback") or {}).get("blockReason", "noma'lum")
        raise ValueError(f"Gemini javob qaytarmadi (sabab: {reason})")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise ValueError("Gemini bo'sh javob qaytardi")
    return text


def ask_gemini(
    messages: list[dict],
    api_key: str,
    model: str = "gemini-2.5-flash",
    session=requests,
) -> str:
    response = session.post(
        GEMINI_URL.format(model=model),
        headers={"x-goog-api-key": api_key},
        json=build_payload(messages),
        timeout=60,
    )
    response.raise_for_status()
    return parse_answer(response.json())
