"""Ko'p qismli (matn + rasm) xabar formati.

Xabar `content` si yo'q bo'lsa `str`, yoki qismlar ro'yxati:
    {"type": "text", "text": "..."}
    {"type": "image", "mime": "image/jpeg", "data": "<base64>"}
"""


def text_of(content) -> str:
    """Tarixga saqlash uchun faqat matn qismini qaytaradi."""
    if isinstance(content, str):
        return content
    return "\n".join(p["text"] for p in content if p["type"] == "text")


def to_openai(messages: list[dict]) -> list[dict]:
    out = []
    for m in messages:
        c = m["content"]
        if isinstance(c, str):
            out.append({"role": m["role"], "content": c})
            continue
        parts = []
        for p in c:
            if p["type"] == "text":
                parts.append({"type": "text", "text": p["text"]})
            else:
                url = f"data:{p['mime']};base64,{p['data']}"
                parts.append({"type": "image_url", "image_url": {"url": url}})
        out.append({"role": m["role"], "content": parts})
    return out


def to_gemini_parts(content) -> list[dict]:
    if isinstance(content, str):
        return [{"text": content}]
    parts = []
    for p in content:
        if p["type"] == "text":
            parts.append({"text": p["text"]})
        else:
            parts.append({"inlineData": {"mimeType": p["mime"], "data": p["data"]}})
    return parts
