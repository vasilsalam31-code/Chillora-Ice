FROM python:3.12-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim

RUN groupadd -g 1000 appuser && \
    useradd -u 1000 -g 1000 -m appuser

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --chown=1000:1000 app.py .
COPY --chown=1000:1000 tests ./tests

RUN mkdir -p /data/uploads /data/thumbs && \
    chown -R 1000:1000 /data

USER 1000:1000

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/healthz')"

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]