
import os
import asyncio
import logging
import requests
from collections import defaultdict

from openai import AsyncOpenAI
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

openai_client = AsyncOpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
history = defaultdict(list)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalomu alaykum! 👋\n\n"
        "Men AI Tog‘a — sun’iy intellekt yordamchingizman.\n"
        "Savolingizni yozing, yordam beraman! 🤖\n\n"
        "/new — yangi suhbat boshlash"
    )


async def new_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    history[update.effective_user.id] = []
    await update.message.reply_text("Yangi suhbat boshlandi! 😊")


def ask_gemini(messages):
    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-2.5-flash:generateContent"
        f"?key={GEMINI_API_KEY}"
    )

    contents = []
    for msg in messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({
            "role": role,
            "parts": [{"text": msg["content"]}]
        })

    response = requests.post(
        url,
        json={"contents": contents},
        timeout=60
    )
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


async def get_ai_answer(user_id, text):
    history[user_id].append({"role": "user", "content": text})
    history[user_id] = history[user_id][-20:]

    messages = [
        {
            "role": "system",
            "content": "You are AI Toga, a helpful and friendly AI assistant. Reply in the user's language."
        }
    ] + history[user_id]

    answer = None

    if openai_client:
        try:
            result = await openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            answer = result.choices[0].message.content
        except Exception:
            logging.exception("OpenAI request failed")

    if not answer and GEMINI_API_KEY:
        try:
            answer = await asyncio.to_thread(ask_gemini, messages)
        except Exception:
            logging.exception("Gemini request failed")

    if not answer:
        answer = "Kechirasiz, hozir AI xizmatiga ulan olmadim. Birozdan keyin urinib ko‘ring."

    history[user_id].append({"role": "assistant", "content": answer})
    return answer


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    await update.message.chat.send_action(ChatAction.TYPING)
    answer = await get_ai_answer(user_id, user_text)

    for i in range(0, len(answer), 4000):
        await update.message.reply_text(answer[i:i + 4000])


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("new", new_chat))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    logging.info("AI Toga bot is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
