# ai-toga-bot
AI Toga Telegram Assistant Bot

Telegram uchun sun'iy intellekt yordamchi. Oddiy matnli javoblar OpenAI (`gpt-4o-mini`) orqali beriladi, u ishlamasa Gemini (`gemini-2.5-flash`) zaxira sifatida ishlaydi.

## Imkoniyatlar
- Suhbat tarixi SQLite'da saqlanadi (bot qayta ishga tushsa ham yo'qolmaydi)
- Foydalanuvchi bo'yicha so'rovlar limiti
- Rasm, PDF, Excel (.xlsx) va CSV fayllarni tahlil qilish — **faqat Claude (Anthropic) orqali** (`ANTHROPIC_API_KEY` kerak; OpenAI/Gemini'ga fayl yuborilmaydi). PDF to'g'ridan-to'g'ri Claude'ga beriladi, skaner qilingan PDF ham o'qiladi.
- `/new` — yangi suhbat, `/stats` — statistika (faqat adminlar uchun)

## Ishga tushirish
```bash
pip install -r requirements.txt
cp .env.example .env   # kalitlarni to'ldiring
export $(grep -v '^#' .env | xargs)
python bot.py
```

## Testlar
```bash
pip install pytest reportlab pypdf
pytest
```

## Tuzilishi
| Fayl | Vazifasi |
|---|---|
| `bot.py` | Telegram handlerlar va asosiy oqim |
| `storage.py` | SQLite tarix |
| `limiter.py` | So'rovlar limiti |
| `gemini.py` | Gemini REST klienti |
| `claude.py` | Claude REST klienti (rasm, PDF, jadval) |
| `files.py` | PDF / Excel / CSV dan matn ajratish |
| `content.py` | Matn + rasm xabar formati (OpenAI/Gemini) |

## Docker
```bash
docker build -t ai-toga-bot .
docker run -d --env-file .env -v toga-data:/data ai-toga-bot
```
