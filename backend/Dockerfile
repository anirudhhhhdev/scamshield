# Production image for the scamshield API (used by Render; also runs anywhere Docker does).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN useradd --create-home --uid 10001 app && chown -R app /app
USER app

ENV ENV=production
EXPOSE 8000
# Render sets $PORT. Uvicorn's own proxy-header handling is OFF: with --forwarded-allow-ips='*'
# it trusted the client-controlled leftmost X-Forwarded-For entry. The app picks the client IP
# itself (app/ratelimit.py: the entry appended by Render, TRUSTED_PROXY_HOPS from the right).
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-proxy-headers"]
