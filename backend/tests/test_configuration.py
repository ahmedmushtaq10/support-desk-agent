import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.app import create_app


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_missing_database_has_no_fallback(self):
        with patch.dict(os.environ, clear=True), patch(
            "backend.app.dotenv_values",
            return_value={},
        ):
            with self.assertRaisesRegex(RuntimeError, "SUPPORT_DESK_DATABASE"):
                create_app()

    def test_process_environment_overrides_local_file(self):
        local_database = self.folder / "local.sqlite3"
        process_database = self.folder / "process.sqlite3"

        with patch.dict(
            os.environ,
            {"SUPPORT_DESK_DATABASE": str(process_database)},
            clear=True,
        ), patch(
            "backend.app.dotenv_values",
            return_value={"SUPPORT_DESK_DATABASE": str(local_database)},
        ):
            app = create_app()

        self.assertEqual(app.config["DATABASE"], process_database)
        self.assertTrue(process_database.is_file())
        self.assertFalse(local_database.exists())

    def test_gemini_key_requires_an_explicit_model(self):
        database = self.folder / "test.sqlite3"

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "test-key"},
            clear=True,
        ), patch("backend.app.dotenv_values", return_value={}):
            with self.assertRaisesRegex(RuntimeError, "GEMINI_MODEL"):
                create_app({"DATABASE": database})

        self.assertFalse(database.exists())
