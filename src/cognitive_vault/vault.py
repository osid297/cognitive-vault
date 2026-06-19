from __future__ import annotations

import secrets
import string
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .crypto import VaultCryptoError, decrypt_payload, encrypt_payload
from .util import normalize_host, now_iso, read_json, write_json


class VaultError(ValueError):
    """Raised for vault-level validation and lookup errors."""


@dataclass
class Credential:
    id: str
    service: str
    url: str
    username: str
    password: str
    notes: str
    created_at: str
    updated_at: str

    def to_json(self) -> dict[str, str]:
        return {
            "id": self.id,
            "service": self.service,
            "url": self.url,
            "username": self.username,
            "password": self.password,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Credential":
        return cls(
            id=str(data["id"]),
            service=str(data["service"]),
            url=str(data["url"]),
            username=str(data["username"]),
            password=str(data["password"]),
            notes=str(data.get("notes", "")),
            created_at=str(data["created_at"]),
            updated_at=str(data["updated_at"]),
        )


class Vault:
    def __init__(self, path: Path, master_password: str, payload: dict[str, Any]) -> None:
        self.path = path
        self._master_password = master_password
        self.payload = payload
        self.entries = [Credential.from_json(entry) for entry in payload.get("entries", [])]

    @classmethod
    def create(cls, path: Path, master_password: str) -> "Vault":
        if path.exists():
            raise VaultError(f"Vault already exists: {path}")
        payload = {
            "schema": 1,
            "created_at": now_iso(),
            "updated_at": now_iso(),
            "entries": [],
        }
        envelope = encrypt_payload(payload, master_password)
        write_json(path, envelope)
        return cls(path, master_password, payload)

    @classmethod
    def open(cls, path: Path, master_password: str) -> "Vault":
        if not path.exists():
            raise VaultError(f"Vault does not exist: {path}")
        try:
            payload = decrypt_payload(read_json(path), master_password)
        except VaultCryptoError:
            raise
        except Exception as exc:
            raise VaultError(f"Could not read vault: {path}") from exc
        return cls(path, master_password, payload)

    def save(self) -> None:
        self.payload["updated_at"] = now_iso()
        self.payload["entries"] = [entry.to_json() for entry in self.entries]
        write_json(self.path, encrypt_payload(self.payload, self._master_password))

    def add(self, service: str, url: str, username: str, password: str, notes: str = "") -> Credential:
        service = service.strip()
        username = username.strip()
        url = url.strip()
        if not service:
            raise VaultError("Service name is required")
        if not username:
            raise VaultError("Username is required")
        if not password:
            raise VaultError("Password is required")
        if not urlparse(url).scheme:
            url = "https://" + url
        timestamp = now_iso()
        credential = Credential(
            id=str(uuid.uuid4()),
            service=service,
            url=url,
            username=username,
            password=password,
            notes=notes.strip(),
            created_at=timestamp,
            updated_at=timestamp,
        )
        self.entries.append(credential)
        self.save()
        return credential

    def list_entries(self) -> list[Credential]:
        return sorted(self.entries, key=lambda item: item.service.lower())

    def find(self, query: str) -> Credential:
        query = query.strip().lower()
        matches = [
            entry
            for entry in self.entries
            if query in entry.service.lower() or query == entry.id.lower() or query in entry.url.lower()
        ]
        if not matches:
            raise VaultError(f"No credential matched {query!r}")
        if len(matches) > 1:
            names = ", ".join(entry.service for entry in matches)
            raise VaultError(f"Query matched multiple credentials: {names}")
        return matches[0]

    def protected_domains(self) -> list[str]:
        domains: list[str] = []
        for entry in self.entries:
            parsed = urlparse(entry.url if "://" in entry.url else "https://" + entry.url)
            if parsed.hostname:
                domains.append(normalize_host(parsed.hostname))
        return sorted(set(domains))


def generate_password(length: int = 20) -> str:
    if length < 12:
        raise VaultError("Generated passwords must be at least 12 characters")
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{}"
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if (
            any(char.islower() for char in password)
            and any(char.isupper() for char in password)
            and any(char.isdigit() for char in password)
            and any(char in "!@#$%^&*()-_=+[]{}" for char in password)
        ):
            return password
