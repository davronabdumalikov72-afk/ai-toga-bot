"""Claude (Anthropic) REST klienti: rasm, PDF va jadvallarni tahlil qilish uchun.

API kaliti sarlavhada (`x-api-key`) yuboriladi.
"""
import requests

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"
DEFAULT_MODEL = "claude-sonnet-5-5"


class ClaudeError(Exception):
    """Anthropic API xatosi: HTTP status va API qaytargan xabar bilan."""

    def __init__(self, status: int, message: str):
        super().__init__(f"Claude API xatosi {status}: {message}")
        self.status = status
        self.message = message


def _api_message(response) -> str:
    try:
        return response.json()["error"]["message"]
    except Exception:
        return (getattr(response, "text", "") or "")[:300]


def _blocks(content) -> list[dict]:
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    blocks = []
    for p in content:
        if p["type"] == "text":
            blocks.append({"type": "text", "text": p["text"]})
        elif p["type"] == "image":
            blocks.append({
                "type": "image",
                "source": {"type": "base64", "media_type": p["mime"], "data": p["data"]},
            })
        elif p["type"] == "document":
            blocks.append({
                "type": "document",
                "source": {"type": "base64", "media_type": p["mime"], "data": p["data"]},
            })
        else:
            raise ValueError(f"Noma'lum qism turi: {p['type']}")
    return blocks


def build_request(messages: list[dict], model: str = DEFAULT_MODEL, max_tokens: int = 2048) -> dict:
    """OpenAI uslubidagi xabarlarni Anthropic Messages formatiga o'tkazadi."""
    system = []
    chat = []
    for m in messages:
        if m["role"] == "system":
            system.append(m["content"] if isinstance(m["content"], str) else "")
            continue
        chat.append({"role": m["role"], "content": _blocks(m["content"])})

    # Anthropic suhbat "user" xabaridan boshlanishini talab qiladi.
    while chat and chat[0]["role"] != "user":
        chat.pop(0)

    payload = {"model": model, "max_tokens": max_tokens, "messages": chat}
    if system:
        payload["system"] = "\n\n".join(s for s in system if s)
    return payload


def parse_answer(data: dict) -> str:
    text = "".join(
        b.get("text", "") for b in data.get("content") or [] if b.get("type") == "text"
    ).strip()
    if not text:
        raise ValueError(f"Claude bo'sh javob qaytardi (stop_reason: {data.get('stop_reason')})")
    return text


def ask_claude(
    messages: list[dict],
    api_key: str,
    model: str = DEFAULT_MODEL,
    session=requests,
) -> str:
    response = session.post(
        ANTHROPIC_URL,
        headers={
            "x-api-key": api_key,
            "anthropic-version": ANTHROPIC_VERSION,
            "content-type": "application/json",
        },
        json=build_request(messages, model),
        timeout=120,
    )
    if not response.ok:
        raise ClaudeError(response.status_code, _api_message(response))
    return parse_answer(response.json())
