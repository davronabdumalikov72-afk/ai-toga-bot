FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    DB_PATH=/data/toga.db

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot.py storage.py limiter.py gemini.py claude.py files.py content.py ./

RUN useradd -m bot && mkdir /data && chown bot /data
USER bot
VOLUME /data

CMD ["python", "bot.py"]
