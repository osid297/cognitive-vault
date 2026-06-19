import tempfile
import unittest
from pathlib import Path

from cognitive_vault.crypto import VaultCryptoError, decrypt_payload, encrypt_payload
from cognitive_vault.vault import Vault


class CryptoVaultTests(unittest.TestCase):
    def test_encrypt_decrypt_round_trip(self):
        payload = {"entries": [{"service": "Example"}]}
        envelope = encrypt_payload(payload, "correct horse battery staple")

        self.assertNotIn("Example", str(envelope))
        self.assertEqual(decrypt_payload(envelope, "correct horse battery staple"), payload)

    def test_wrong_password_fails(self):
        envelope = encrypt_payload({"entries": []}, "right password")

        with self.assertRaises(VaultCryptoError):
            decrypt_payload(envelope, "wrong password")

    def test_vault_add_and_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.vault.json"
            vault = Vault.create(path, "master passphrase")
            vault.add("Example", "https://example.com", "alice", "secret")

            reopened = Vault.open(path, "master passphrase")
            entries = reopened.list_entries()
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0].service, "Example")
            self.assertEqual(reopened.protected_domains(), ["example.com"])


if __name__ == "__main__":
    unittest.main()
