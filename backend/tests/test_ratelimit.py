"""Shared rate limiter: burst, window expiry, bucket/ip isolation."""
import unittest

from app import repositories as repo
from tests.harness import make_test_db


class RateLimitTests(unittest.TestCase):
  def setUp(self):
    self.conn = make_test_db()
    self.addCleanup(self.conn.close)

  def test_allows_burst_then_denies(self):
    got = [repo.rate_allowed(self.conn, "1.1.1.1", "/auth", 3, 60, now=1000.0)
           for _ in range(5)]
    self.assertEqual(got, [True, True, True, False, False])

  def test_window_expiry_resets(self):
    for _ in range(3):
      self.assertTrue(repo.rate_allowed(self.conn, "1.1.1.1", "/auth", 3, 60, now=1000.0))
    self.assertFalse(repo.rate_allowed(self.conn, "1.1.1.1", "/auth", 3, 60, now=1000.0))
    self.assertTrue(repo.rate_allowed(self.conn, "1.1.1.1", "/auth", 3, 60, now=1060.0))

  def test_buckets_and_ips_isolated(self):
    for _ in range(2):
      self.assertTrue(repo.rate_allowed(self.conn, "1.1.1.1", "/auth", 2, 60, now=1000.0))
    self.assertFalse(repo.rate_allowed(self.conn, "1.1.1.1", "/auth", 2, 60, now=1000.0))
    self.assertTrue(repo.rate_allowed(self.conn, "1.1.1.1", "/tutor", 2, 60, now=1000.0))
    self.assertTrue(repo.rate_allowed(self.conn, "2.2.2.2", "/auth", 2, 60, now=1000.0))


if __name__ == "__main__":
  unittest.main()
