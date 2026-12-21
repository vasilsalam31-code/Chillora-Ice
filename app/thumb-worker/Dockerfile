FROM python:3.12-slim AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim

RUN groupadd -g 1000 appuser && \
    useradd -u 1000 -g 1000 -m appuser

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --chown=1000:1000 worker.py .

RUN mkdir -p /data/uploads /data/thumbs && \
    chown -R 1000:1000 /data

USER 1000:1000

CMD ["python", "-u", "worker.py"]