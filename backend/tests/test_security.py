"""Security primitives: hashing + JWT."""
import time
import unittest

from app.security import create_token, decode_token, hash_password, verify_password


class SecurityTests(unittest.TestCase):
  def test_hash_roundtrip_and_salt(self):
    a, b = hash_password("Password123!"), hash_password("Password123!")
    self.assertNotEqual(a, b)  # unique salts
    self.assertTrue(verify_password("Password123!", a))
    self.assertFalse(verify_password("password123!", a))
    self.assertFalse(verify_password("Password123!", "garbage"))

  def test_token_roundtrip(self):
    tok = create_token(42, "learner")
    claims = decode_token(tok)
    self.assertEqual(claims["sub"], 42)
    self.assertEqual(claims["role"], "learner")

  def test_token_tamper_and_expiry(self):
    tok = create_token(7)
    head, pay, _ = tok.split(".")
    self.assertIsNone(decode_token(f"{head}.{pay}.AAAA"))
    self.assertIsNone(decode_token("not-a-token"))
    expired = create_token(7, minutes=-1)
    time.sleep(0.01)
    self.assertIsNone(decode_token(expired))


if __name__ == "__main__":
  unittest.main()
