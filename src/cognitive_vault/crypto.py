"""Cryptographic helpers for the local encrypted vault."""

from __future__ import annotations

import base64
import json
import os
from dataclasses import asdict, dataclass
from typing import Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id


class VaultCryptoError(ValueError):
    """Raised when vault encryption or decryption fails."""


@dataclass(frozen=True, slots=True)
class KdfConfig:
    name: str = "argon2id"
    key_bytes: int = 32
    salt_bytes: int = 16
    memory_cost_kib: int = 32768
    iterations: int = 3
    lanes: int = 2


DEFAULT_KDF = KdfConfig()
DOCUMENT_VERSION = 1


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii")


def _unb64(data: str) -> bytes:
    return base64.urlsafe_b64decode(data.encode("ascii"))


def derive_key(master_password: str, salt: bytes, config: KdfConfig = DEFAULT_KDF) -> bytes:
    """Derive a 256-bit AES key from the master password with Argon2id."""
    if not master_password:
        raise VaultCryptoError("Master password must not be empty.")
    if len(salt) < 16:
        raise VaultCryptoError("Salt must be at least 16 bytes.")
    kdf = Argon2id(
        salt=salt,
        length=config.key_bytes,
        iterations=config.iterations,
        lanes=config.lanes,
        memory_cost=config.memory_cost_kib,
    )
    return kdf.derive(master_password.encode("utf-8"))


def encrypt_document(payload: dict[str, Any], master_password: str) -> dict[str, Any]:
    """Encrypt a JSON-serializable payload into the vault file format."""
    salt = os.urandom(DEFAULT_KDF.salt_bytes)
    key = derive_key(master_password, salt)
    nonce = os.urandom(12)
    plaintext = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
    kdf_data = asdict(DEFAULT_KDF)
    kdf_data["salt_b64"] = _b64(salt)
    return {
        "version": DOCUMENT_VERSION,
        "kdf": kdf_data,
        "cipher": {
            "name": "AES-256-GCM",
            "nonce_b64": _b64(nonce),
            "ciphertext_b64": _b64(ciphertext),
        },
    }


def decrypt_document(document: dict[str, Any], master_password: str) -> dict[str, Any]:
    """Decrypt a vault document and return the JSON payload."""
    try:
        if document.get("version") != DOCUMENT_VERSION:
            raise VaultCryptoError("Unsupported vault document version.")
        kdf_data = document["kdf"]
        if kdf_data.get("name") != "argon2id":
            raise VaultCryptoError("Unsupported key derivation function.")
        config = KdfConfig(
            key_bytes=int(kdf_data.get("key_bytes", 32)),
            salt_bytes=int(kdf_data.get("salt_bytes", 16)),
            memory_cost_kib=int(kdf_data["memory_cost_kib"]),
            iterations=int(kdf_data["iterations"]),
            lanes=int(kdf_data["lanes"]),
        )
        key = derive_key(master_password, _unb64(kdf_data["salt_b64"]), config)
        cipher = document["cipher"]
        if cipher.get("name") != "AES-256-GCM":
            raise VaultCryptoError("Unsupported cipher.")
        plaintext = AESGCM(key).decrypt(
            _unb64(cipher["nonce_b64"]),
            _unb64(cipher["ciphertext_b64"]),
            None,
        )
        return json.loads(plaintext.decode("utf-8"))
    except (KeyError, TypeError, json.JSONDecodeError, InvalidTag) as exc:
        raise VaultCryptoError("Vault could not be decrypted. Check the master password or file.") from exc
