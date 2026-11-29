"""Settings: prod JWT fail-fast, DATABASE_URL validation."""
import os
import unittest
from unittest.mock import patch

from app import config
from app.config import get_settings


class ConfigTests(unittest.TestCase):
  def tearDown(self):
    get_settings.cache_clear()

  def _settings(self, env):
    with patch.dict(os.environ, env, clear=False):
      get_settings.cache_clear()
      return get_settings()

  def test_dev_defaults_boot(self):
    with patch.dict(os.environ, {}, clear=True):
      get_settings.cache_clear()
      s = get_settings()
    self.assertFalse(s.is_prod)
    self.assertTrue(s.DATABASE_URL.startswith("sqlite:///"))
    self.assertEqual(s.JWT_SECRET, config.DEV_JWT_SECRET)

  def test_prod_rejects_dev_secret(self):
    with self.assertRaises(RuntimeError):
      self._settings({"ENV": "prod"})
    with self.assertRaises(RuntimeError):
      self._settings({"ENV": "production", "JWT_SECRET": config.DEV_JWT_SECRET})

  def test_prod_rejects_short_secret(self):
    with self.assertRaises(RuntimeError):
      self._settings({"ENV": "prod", "JWT_SECRET": "short"})

  def test_prod_accepts_strong_secret(self):
    s = self._settings({"ENV": "prod", "JWT_SECRET": "x" * 64})
    self.assertTrue(s.is_prod)

  def test_bad_database_scheme_rejected(self):
    with self.assertRaises(RuntimeError):
      self._settings({"DATABASE_URL": "mysql://u:p@h/db"})

  def test_postgres_schemes_accepted(self):
    for url in ("postgresql://u:p@h:5432/db", "postgres://u:p@h/db",
                "postgresql+psycopg2://u:p@h/db", "postgresql+psycopg://u:p@h/db"):
      s = self._settings({"DATABASE_URL": url})
      self.assertTrue(s.DATABASE_URL.startswith(url.split("+")[0].split(":")[0]))


if __name__ == "__main__":
  unittest.main()
