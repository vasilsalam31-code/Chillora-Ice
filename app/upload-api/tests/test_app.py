
import io
import os
import unittest
from unittest.mock import patch, MagicMock

from PIL import Image

from app import app


class UploadApiTests(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def create_test_image(self):
        image_buffer = io.BytesIO()

        image = Image.new("RGB", (100, 100), color="blue")
        image.save(image_buffer, format="PNG")
        image_buffer.seek(0)

        return image_buffer

    def test_healthz(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    @patch("app.get_db_connection")
    def test_upload_valid_image(self, mock_db):
        # Mock the database connection context manager
        connection = MagicMock()
        mock_db.return_value.__enter__.return_value = connection

        image_buffer = self.create_test_image()

        response = self.client.post(
            "/uploads",
            data={
                "image": (
                    image_buffer,
                    "test.png"
                )
            },
            content_type="multipart/form-data"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["status"], "pending")
        self.assertIn("upload_id", response.json)

        # Verify that the API executed a database query
        connection.execute.assert_called_once()

    @patch("app.get_db_connection")
    def test_upload_status_not_found(self, mock_db):
        connection = MagicMock()
        mock_db.return_value.__enter__.return_value = connection

        connection.execute.return_value.fetchone.return_value = None

        response = self.client.get(
            "/uploads/00000000-0000-0000-0000-000000000000"
        )

        self.assertEqual(response.status_code, 404)

    def test_upload_without_image(self):
        response = self.client.post(
            "/uploads",
            data={},
            content_type="multipart/form-data"
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
