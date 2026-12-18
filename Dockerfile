FROM python:3.12-slim
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends openssl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY main.py presence.py watcher.py rest_sender.py enqueue.py queue.py ./
ENV PYTHONUNBUFFERED=1 \
    FORMATION_BOT_DB=/data/queue.db \
    FORMATION_WATCHER_DB=/data/watcher.db \
    FORMATION_RSA_PRIVATE_KEY_PATH=/data/formation-key.pem \
    FORMATION_PUBLIC_URL=https://jessy-droid.github.io/formation-jules-ferry/
VOLUME ["/data"]
CMD ["python", "main.py"]
