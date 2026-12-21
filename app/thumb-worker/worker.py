
import os
import time
import json
import logging
from datetime import datetime, timezone

import psycopg
from PIL import Image

UPLOAD_DIR = "/data/uploads"
THUMB_DIR = "/data/thumbs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)


def log_event(level, message, upload_id=None, error=None, duration_ms=None):
    event = {
        "time": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "service": "thumb-worker",
        "message": message
    }

    if upload_id:
        event["upload_id"] = upload_id
    if error:
        event["error"] = str(error)
    if duration_ms is not None:
        event["duration_ms"] = duration_ms

    print(json.dumps(event), flush=True)


def get_db_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "postgres"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "chillora"),
        user=os.getenv("DB_USER", "chillora_user"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5
    )


def process_upload(upload_id):
    start = time.time()

    try:
        source = os.path.join(UPLOAD_DIR, f"{upload_id}.jpg")
        destination = os.path.join(THUMB_DIR, f"{upload_id}.jpg")

        if not os.path.exists(source):
            raise FileNotFoundError(f"Original image not found: {source}")

        with Image.open(source) as image:
            image.thumbnail((200, 200))
            image.convert("RGB").save(destination, "JPEG", quality=85)

        with get_db_connection() as conn:
            conn.execute(
                "UPDATE uploads SET status = %s WHERE upload_id = %s",
                ("done", upload_id)
            )

        duration_ms = round((time.time() - start) * 1000)

        log_event(
            "INFO",
            "Thumbnail created successfully",
            upload_id,
            duration_ms=duration_ms
        )

    except Exception as error:
        duration_ms = round((time.time() - start) * 1000)
        log_event(
            "ERROR",
            "Thumbnail processing failed",
            upload_id,
            error,
            duration_ms
        )


def main():
    log_event("INFO", "Thumbnail worker started")

    while True:
        try:
            with get_db_connection() as conn:
                rows = conn.execute(
                    """
                    SELECT upload_id
                    FROM uploads
                    WHERE status = %s
                    ORDER BY created_at
                    LIMIT 10
                    """,
                    ("pending",)
                ).fetchall()

            for row in rows:
                process_upload(str(row[0]))

        except Exception as error:
            log_event("ERROR", "Worker database polling failed", error=error)

        time.sleep(5)


if __name__ == "__main__":
    main()
