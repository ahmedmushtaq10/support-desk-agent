import tempfile
import unittest
from pathlib import Path

from backend.app import create_app


class FrontendAccessTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.origin = "http://127.0.0.1:8000"
        self.client = create_app(
            {
                "TESTING": True,
                "DATABASE": Path(folder) / "test.sqlite3",
                "FRONTEND_ORIGIN": self.origin,
            },
        ).test_client()

    def test_frontend_can_preflight_and_create_ticket(self):
        # Simulate the browser's permission check before sending cross-origin JSON.
        preflight = self.client.options(
            "/api/tickets",
            headers={
                "Origin": self.origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(preflight.headers["Access-Control-Allow-Origin"], self.origin)
        self.assertIn("POST", preflight.headers["Access-Control-Allow-Methods"])
        self.assertIn("PATCH", preflight.headers["Access-Control-Allow-Methods"])
        self.assertEqual(preflight.headers["Access-Control-Allow-Headers"], "Content-Type")

        created = self.client.post(
            "/api/tickets",
            headers={"Origin": self.origin},
            json={"title": "Example", "description": "Created by the frontend."},
        )

        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.headers["Access-Control-Allow-Origin"], self.origin)

    def test_unapproved_origin_cannot_write(self):
        refused = self.client.post(
            "/api/tickets",
            headers={"Origin": "https://other.example"},
            json={"title": "Example", "description": "This must not be saved."},
        )

        self.assertEqual(refused.status_code, 403)
        self.assertNotIn("Access-Control-Allow-Origin", refused.headers)
        self.assertEqual(self.client.get("/api/tickets").get_json(), [])
