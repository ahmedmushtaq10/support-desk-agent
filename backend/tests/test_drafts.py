import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.app import create_app


class DraftTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.app = create_app({
            "TESTING": True,
            "DATABASE": Path(folder) / "test.sqlite3",
            "GEMINI_API_KEY": None,
        })
        self.client = self.app.test_client()
        response = self.client.post(
            "/api/tickets", json={"title": "Password reset", "description": "The link expired."}
        )
        self.path = f"/api/tickets/{response.get_json()['id']}/draft"

    def test_gemini_is_optional(self):
        self.assertEqual(self.client.post(self.path).status_code, 503)
        self.assertEqual(self.client.get("/api/config").get_json(), {"gemini_enabled": False})

    @patch("backend.gemini.generate_content")
    def test_model_can_search_then_draft_with_articles(self, generate):
        self.app.config["GEMINI_API_KEY"] = "fake-test-key"
        self.assertEqual(self.client.get("/api/config").get_json(), {"gemini_enabled": True})
        model_turn = {"role": "model", "parts": [{
            "thoughtSignature": "test-signature",
            "functionCall": {
                "id": "search-1", "name": "search_articles", "args": {"query": "password reset"}
            },
        }]}
        captured = []

        def respond(key, model, payload):
            if not captured:
                captured.append(True)
                self.assertEqual(len(payload["contents"]), 1)
                return model_turn
            self.assertEqual(payload["contents"][1], model_turn)
            self.assertEqual(payload["toolConfig"]["functionCallingConfig"]["mode"], "NONE")
            result = payload["contents"][2]["parts"][0]["functionResponse"]
            self.assertEqual(result["id"], "search-1")
            self.assertEqual(result["response"]["articles"][0]["title"], "Reset a password")
            return {"parts": [{"text": "Please request a new password reset link."}]}

        generate.side_effect = respond
        response = self.client.post(self.path)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(generate.call_count, 2)
        self.assertEqual(response.get_json()["sources"], ["Reset a password"])
        self.assertIn("new password reset link", response.get_json()["draft"])

    @patch("backend.gemini.generate_content")
    def test_invalid_tool_arguments_are_rejected(self, generate):
        self.app.config["GEMINI_API_KEY"] = "fake-test-key"
        generate.return_value = {"parts": [{
            "functionCall": {"name": "search_articles", "args": {"query": ["invalid"]}}
        }]}
        self.assertEqual(self.client.post(self.path).status_code, 502)
        generate.assert_called_once()