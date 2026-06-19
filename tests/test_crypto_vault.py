from pathlib import Path

import pytest

from cognitive_vault.crypto import VaultCryptoError, decrypt_document, encrypt_document
from cognitive_vault.vault import Vault


def test_encrypt_decrypt_roundtrip():
    document = encrypt_document({"entries": [{"service": "demo"}]}, "correct horse battery staple")
    payload = decrypt_document(document, "correct horse battery staple")
    assert payload["entries"][0]["service"] == "demo"
    with pytest.raises(VaultCryptoError):
        decrypt_document(document, "wrong password")


def test_vault_persists_and_masks_password(tmp_path: Path):
    vault_path = tmp_path / "vault.cvault"
    vault = Vault.create(vault_path, "master-secret", protected_domains=["example-bank.com"])
    vault.add_entry(
        service="Demo Bank",
        url="https://example-bank.com/login",
        username="student",
        password="not-a-real-password",
    )

    reopened = Vault.open(vault_path, "master-secret")
    entries = reopened.list_entries(masked=True)
    assert entries[0]["service"] == "Demo Bank"
    assert entries[0]["password"].startswith("***")
    assert reopened.autofill_payload("https://example-bank.com/login")["username"] == "student"
