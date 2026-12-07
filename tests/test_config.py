import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.config import load_settings


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_cwd = os.getcwd()
        os.chdir(self.temp_dir.name)
        self.dotenv_patcher = patch("app.config.load_dotenv")
        self.dotenv_patcher.start()

    def tearDown(self):
        self.dotenv_patcher.stop()
        os.chdir(self.previous_cwd)
        self.temp_dir.cleanup()

    def test_load_valid_settings_and_create_database_directory(self):
        with patch.dict(os.environ, {
            "SPLUS_BOT_TOKEN": "123456:valid_test_token",
            "ADMIN_ID": "123456789",
            "DATABASE_PATH": "data/test.sqlite3",
        }, clear=True):
            settings = load_settings()

        self.assertEqual(settings.admin_id, 123456789)
        self.assertEqual(settings.database_path, "data/test.sqlite3")
        self.assertTrue(Path("data").is_dir())
        self.assertEqual(settings.game_display_name, "Nɇptøn")

    def test_allow_zero_admin_id_for_initial_id_discovery(self):
        with patch.dict(os.environ, {
            "SPLUS_BOT_TOKEN": "123456:valid_test_token",
            "ADMIN_ID": "0",
        }, clear=True):
            settings = load_settings()

        self.assertEqual(settings.admin_id, 0)

    def test_reject_missing_or_malformed_tokens(self):
        invalid_tokens = [
            "",
            "PUT_YOUR_TOKEN_HERE",
            "token-without-colon",
            "123456:token with spaces",
            "123456:token>bad",
            "termux-clipboard-get > /tmp/token",
        ]
        for token in invalid_tokens:
            with self.subTest(token=token):
                with patch.dict(os.environ, {
                    "SPLUS_BOT_TOKEN": token,
                    "ADMIN_ID": "123",
                }, clear=True):
                    with self.assertRaisesRegex(RuntimeError, "SPLUS_BOT_TOKEN"):
                        load_settings()

    def test_reject_non_numeric_admin_id(self):
        for admin_id in ("", "abc", "-1", "12.5"):
            with self.subTest(admin_id=admin_id):
                with patch.dict(os.environ, {
                    "SPLUS_BOT_TOKEN": "123456:valid_test_token",
                    "ADMIN_ID": admin_id,
                }, clear=True):
                    with self.assertRaisesRegex(RuntimeError, "ADMIN_ID"):
                        load_settings()


if __name__ == "__main__":
    unittest.main()
