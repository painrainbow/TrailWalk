import unittest
from app.services.security import hash_password, verify_password, token_hash

class SecurityTests(unittest.TestCase):
    def test_password(self):
        password = 'example password 123'
        stored = hash_password(password)
        self.assertTrue(verify_password(password, stored))
        self.assertFalse(verify_password('wrong password', stored))
        self.assertNotEqual(stored, hash_password(password))
        self.assertNotIn(password, stored)

    def test_invalid_hash(self):
        self.assertFalse(verify_password('example password 123', 'invalid'))

    def test_token_hash(self):
        self.assertEqual(len(token_hash('example')), 64)
        self.assertNotEqual(token_hash('example'), token_hash('another'))
