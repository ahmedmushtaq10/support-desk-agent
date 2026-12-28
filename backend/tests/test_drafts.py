import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.app import create_app
from backend.gemini import GeminiError, generate_content


class DraftTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": Path(folder) / "test.sqlite3",
                "GEMINI_API_KEY": None,
            },
        )
        self.client = self.app.test_client()

        response = self.client.post(
            "/api/tickets",
            json={
                "title": "Password reset",
                "description": "The link expired.",
            },
        )
        self.path = f"/api/tickets/{response.get_json()['id']}/draft"

    def test_gemini_is_optional(self):
        self.assertEqual(self.client.post(self.path).status_code, 503)
        self.assertEqual(
            self.client.get("/api/config").get_json(),
            {"gemini_enabled": False},
        )

    @patch("backend.gemini.generate_content")
    def test_model_can_search_then_draft_with_articles(self, generate):
        self.app.config["GEMINI_API_KEY"] = "fake-test-key"
        self.assertEqual(
            self.client.get("/api/config").get_json(),
            {"gemini_enabled": True},
        )

        model_turn = {
            "role": "model",
            "parts": [
                {
                    "thoughtSignature": "test-signature",
                    "functionCall": {
                        "id": "search-1",
                        "name": "search_articles",
                        "args": {"query": "password reset"},
                    },
                },
            ],
        }
        captured = []

        def respond(key, model, payload):
            # Simulate the two model turns without credentials or a network request.
            if not captured:
                captured.append(True)
                self.assertEqual(len(payload["contents"]), 1)
                return model_turn

            self.assertEqual(payload["contents"][1], model_turn)
            self.assertEqual(payload["toolConfig"]["functionCallingConfig"]["mode"], "NONE")
            result = payload["contents"][2]["parts"][0]["functionResponse"]
            self.assertEqual(result["id"], "search-1")
            self.assertEqual(
                result["response"]["articles"][0]["title"],
                "Reset a password",
            )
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
        generate.return_value = {
            "parts": [
                {
                    "functionCall": {
                        "name": "search_articles",
                        "args": {"query": ["invalid"]},
                    },
                },
            ],
        }

        self.assertEqual(self.client.post(self.path).status_code, 502)
        generate.assert_called_once()

    @patch("backend.gemini.generate_content")
    def test_model_skipping_search_returns_an_error(self, generate):
        self.app.config["GEMINI_API_KEY"] = "fake-test-key"
        generate.return_value = {"parts": [{"text": "An unsupported reply."}]}

        response = self.client.post(self.path)

        self.assertEqual(response.status_code, 502)
        self.assertIn("did not search", response.get_json()["error"])
        generate.assert_called_once()

    @patch("backend.gemini.generate_content")
    def test_empty_search_asks_for_clarification(self, generate):
        self.app.config["GEMINI_API_KEY"] = "fake-test-key"
        generate.return_value = {
            "parts": [
                {
                    "functionCall": {
                        "name": "search_articles",
                        "args": {"query": "thermostat"},
                    },
                },
            ],
        }

        response = self.client.post(self.path)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["sources"], [])
        self.assertIn("share a few more details", response.get_json()["draft"])
        generate.assert_called_once()

    @patch("backend.gemini.urlopen")
    def test_incomplete_model_response_is_not_used(self, open_url):
        # A partial response may include text even without a finish reason.
        open_url.return_value.__enter__.return_value.read.return_value = (
            b'{"candidates":[{"content":{"parts":[{"text":"Partial draft"}]}}]}'
        )

        with self.assertRaisesRegex(GeminiError, "did not complete"):
            generate_content("fake-test-key", "fake-model", {})

    @patch("backend.gemini.urlopen")
    def test_dotted_model_id_is_used_in_the_gemini_url(self, open_url):
        open_url.return_value.__enter__.return_value.read.return_value = (
            b'{"candidates":[{"finishReason":"STOP",'
            b'"content":{"parts":[{"text":"Draft"}]}}]}'
        )

        result = generate_content("fake-test-key", "gemini-3.1-flash-lite", {})

        self.assertEqual(result, {"parts": [{"text": "Draft"}]})
        request = open_url.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "https://generativelanguage.googleapis.com/v1beta/models/"
            "gemini-3.1-flash-lite:generateContent",
        )

    @patch("backend.gemini.urlopen")
    def test_model_resource_name_is_rejected_before_the_request(self, open_url):
        with self.assertRaisesRegex(GeminiError, "without a prefix"):
            generate_content("fake-test-key", "models/gemini-3.1-flash-lite", {})

        open_url.assert_not_called()
