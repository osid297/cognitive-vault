from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

from .util import b64decode, b64encode


KDF_NAME = "argon2id"
KDF_LENGTH = 32
KDF_ITERATIONS = 3
KDF_LANES = 4
KDF_MEMORY_COST_KIB = 64 * 1024
SALT_LENGTH = 16
NONCE_LENGTH = 12
ENVELOPE_VERSION = 1


class VaultCryptoError(ValueError):
    """Raised when encrypted vault data cannot be decrypted or verified."""


@dataclass(frozen=True)
class KdfParameters:
    salt: bytes
    length: int = KDF_LENGTH
    iterations: int = KDF_ITERATIONS
    lanes: int = KDF_LANES
    memory_cost: int = KDF_MEMORY_COST_KIB

    def to_json(self) -> dict[str, Any]:
        return {
            "name": KDF_NAME,
            "salt": b64encode(self.salt),
            "length": self.length,
            "iterations": self.iterations,
            "lanes": self.lanes,
            "memory_cost_kib": self.memory_cost,
        }

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "KdfParameters":
        if data.get("name") != KDF_NAME:
            raise VaultCryptoError(f"Unsupported KDF: {data.get('name')!r}")
        return cls(
            salt=b64decode(str(data["salt"])),
            length=int(data["length"]),
            iterations=int(data["iterations"]),
            lanes=int(data["lanes"]),
            memory_cost=int(data["memory_cost_kib"]),
        )


def new_kdf_parameters() -> KdfParameters:
    return KdfParameters(salt=os.urandom(SALT_LENGTH))


def derive_key(master_password: str, params: KdfParameters) -> bytes:
    if not master_password:
        raise VaultCryptoError("Master password must not be empty")
    kdf = Argon2id(
        salt=params.salt,
        length=params.length,
        iterations=params.iterations,
        lanes=params.lanes,
        memory_cost=params.memory_cost,
    )
    return kdf.derive(master_password.encode("utf-8"))


def encrypt_payload(payload: dict[str, Any], master_password: str) -> dict[str, Any]:
    params = new_kdf_parameters()
    key = derive_key(master_password, params)
    nonce = os.urandom(NONCE_LENGTH)
    plaintext = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, associated_data=None)
    return {
        "version": ENVELOPE_VERSION,
        "kdf": params.to_json(),
        "cipher": "aes-256-gcm",
        "nonce": b64encode(nonce),
        "ciphertext": b64encode(ciphertext),
    }


def decrypt_payload(envelope: dict[str, Any], master_password: str) -> dict[str, Any]:
    if int(envelope.get("version", 0)) != ENVELOPE_VERSION:
        raise VaultCryptoError(f"Unsupported vault version: {envelope.get('version')!r}")
    if envelope.get("cipher") != "aes-256-gcm":
        raise VaultCryptoError(f"Unsupported cipher: {envelope.get('cipher')!r}")
    try:
        params = KdfParameters.from_json(envelope["kdf"])
        key = derive_key(master_password, params)
        nonce = b64decode(str(envelope["nonce"]))
        ciphertext = b64decode(str(envelope["ciphertext"]))
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, associated_data=None)
        payload = json.loads(plaintext.decode("utf-8"))
    except (InvalidTag, KeyError, TypeError, ValueError) as exc:
        raise VaultCryptoError("Could not decrypt vault. Check the master password or file integrity.") from exc
    if not isinstance(payload, dict):
        raise VaultCryptoError("Decrypted payload is not a JSON object")
    return payload
