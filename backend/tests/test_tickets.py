import tempfile
import unittest
from pathlib import Path

from backend.app import create_app


class TicketTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.database = Path(folder) / "test.sqlite3"
        self.config = {"TESTING": True, "DATABASE": self.database}
        self.client = create_app(self.config).test_client()

    def test_ticket_survives_restart_and_can_be_resolved(self):
        created = self.client.post(
            "/api/tickets",
            json={"title": " Login issue ", "description": "The sign-in link expired."},
        )

        self.assertEqual(created.status_code, 201)
        ticket = created.get_json()
        self.assertEqual(ticket["title"], "Login issue")
        self.assertEqual(ticket["status"], "open")

        # A new app instance can only recover the ticket from the same database.
        restarted = create_app(self.config).test_client()
        self.assertEqual(restarted.get("/api/tickets").get_json(), [ticket])

        path = f"/api/tickets/{ticket['id']}/resolve"
        self.assertEqual(restarted.patch(path).get_json()["status"], "resolved")
        self.assertEqual(restarted.patch(path).status_code, 200)
        self.assertEqual(
            create_app(self.config).test_client().get("/api/tickets").get_json()[0]["status"],
            "resolved",
        )

    def test_invalid_body_is_rejected_without_inserting_a_ticket(self):
        invalid = self.client.post(
            "/api/tickets",
            json={"title": "  ", "description": "Example"},
        )

        self.assertEqual(invalid.status_code, 400)
        self.assertIn("error", invalid.get_json())
        self.assertEqual(self.client.get("/api/tickets").get_json(), [])

    def test_malformed_json_gets_a_json_error(self):
        response = self.client.post(
            "/api/tickets",
            data="{",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_missing_ticket_returns_not_found(self):
        self.assertEqual(self.client.patch("/api/tickets/404/resolve").status_code, 404)
