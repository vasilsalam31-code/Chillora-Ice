
import os
import json
import uuid
import logging
from datetime import datetime, timezone

import psycopg
from flask import Flask, request, jsonify, send_file
from PIL import Image

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

UPLOAD_DIR = "/data/uploads"
THUMB_DIR = "/data/thumbs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)


def log_event(level, service, message, upload_id=None, error=None):
    event = {
        "time": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "service": service,
        "message": message
    }
    if upload_id:
        event["upload_id"] = upload_id
    if error:
        event["error"] = str(error)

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


@app.route("/healthz", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/uploads", methods=["POST"])
def upload():
    upload_id = str(uuid.uuid4())

    try:
        if "image" not in request.files:
            return jsonify({"error": "Image file is required"}), 400

        image_file = request.files["image"]

        if not image_file.filename:
            return jsonify({"error": "No file selected"}), 400

        image = Image.open(image_file.stream)
        image.load()

        file_path = os.path.join(UPLOAD_DIR, f"{upload_id}.jpg")
        image.convert("RGB").save(file_path, format="JPEG", quality=90)

        with get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO uploads (upload_id, status)
                VALUES (%s, %s)
                """,
                (upload_id, "pending")
            )

        log_event("INFO", "upload-api", "Image uploaded successfully", upload_id)

        return jsonify({
            "upload_id": upload_id,
            "status": "pending"
        }), 201

    except Exception as error:
        file_path = os.path.join(UPLOAD_DIR, f"{upload_id}.jpg")
        if os.path.exists(file_path):
            os.remove(file_path)

        log_event("ERROR", "upload-api", "Upload failed", upload_id, error)
        return jsonify({"error": str(error)}), 500


@app.route("/uploads/<upload_id>", methods=["GET"])
def get_upload(upload_id):
    try:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT status FROM uploads WHERE upload_id = %s",
                (upload_id,)
            ).fetchone()

        if not row:
            return jsonify({"error": "Upload not found"}), 404

        return jsonify({
            "upload_id": upload_id,
            "status": row[0]
        }), 200

    except Exception as error:
        log_event("ERROR", "upload-api", "Status lookup failed", upload_id, error)
        return jsonify({"error": str(error)}), 500


@app.route("/uploads/<upload_id>/thumb", methods=["GET"])
def get_thumbnail(upload_id):
    try:
        thumb_path = os.path.join(THUMB_DIR, f"{upload_id}.jpg")

        if not os.path.exists(thumb_path):
            return jsonify({"error": "Thumbnail not ready"}), 404

        return send_file(thumb_path, mimetype="image/jpeg")

    except Exception as error:
        log_event("ERROR", "upload-api", "Thumbnail retrieval failed", upload_id, error)
        return jsonify({"error": str(error)}), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Image must be smaller than 10 MB"}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
