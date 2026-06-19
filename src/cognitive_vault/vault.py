"""Encrypted local password vault."""

from __future__ import annotations

import json
import uuid
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .crypto import decrypt_document, encrypt_document
from .models import VaultEntry


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def normalize_url(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("URL is required.")
    if "://" not in cleaned:
        cleaned = "https://" + cleaned
    parsed = urlparse(cleaned)
    if not parsed.hostname:
        raise ValueError("URL must include a hostname.")
    return cleaned


def hostname_for(value: str) -> str:
    parsed = urlparse(normalize_url(value))
    return (parsed.hostname or "").lower().strip(".")


class Vault:
    """In-memory unlocked vault backed by one encrypted JSON file."""

    def __init__(
        self,
        path: Path,
        master_password: str,
        entries: list[VaultEntry] | None = None,
        protected_domains: list[str] | None = None,
        created_at: str | None = None,
    ) -> None:
        self.path = path
        self._master_password = master_password
        self.entries = entries or []
        self.protected_domains = protected_domains or ["example-bank.com", "university.edu", "github.com"]
        self.created_at = created_at or utc_now()
        self.updated_at = utc_now()

    @classmethod
    def create(
        cls,
        path: str | Path,
        master_password: str,
        protected_domains: list[str] | None = None,
    ) -> "Vault":
        vault = cls(Path(path), master_password, protected_domains=protected_domains)
        vault.save()
        return vault

    @classmethod
    def open(cls, path: str | Path, master_password: str) -> "Vault":
        document = json.loads(Path(path).read_text(encoding="utf-8"))
        payload = decrypt_document(document, master_password)
        entries = [VaultEntry(**entry) for entry in payload.get("entries", [])]
        return cls(
            Path(path),
            master_password,
            entries=entries,
            protected_domains=payload.get("protected_domains") or [],
            created_at=payload.get("created_at"),
        )

    def add_entry(
        self,
        service: str,
        url: str,
        username: str,
        password: str,
        notes: str = "",
        priority: str = "normal",
    ) -> VaultEntry:
        if not service.strip():
            raise ValueError("Service name is required.")
        if not username.strip():
            raise ValueError("Username is required.")
        if not password:
            raise ValueError("Password is required.")
        now = utc_now()
        entry = VaultEntry(
            id=str(uuid.uuid4()),
            service=service.strip(),
            url=normalize_url(url),
            username=username.strip(),
            password=password,
            notes=notes.strip(),
            priority=priority.strip() or "normal",
            created_at=now,
            updated_at=now,
        )
        self.entries.append(entry)
        host = hostname_for(entry.url)
        if host not in self.protected_domains:
            self.protected_domains.append(host)
        self.save()
        return entry

    def list_entries(self, masked: bool = True) -> list[dict[str, Any]]:
        return [entry.masked() if masked else asdict(entry) for entry in self.entries]

    def find_candidates(self, url: str) -> list[VaultEntry]:
        host = hostname_for(url)
        candidates: list[VaultEntry] = []
        for entry in self.entries:
            entry_host = hostname_for(entry.url)
            if host == entry_host or host.endswith("." + entry_host):
                candidates.append(entry)
        return candidates

    def autofill_payload(self, url: str) -> dict[str, str] | None:
        candidates = self.find_candidates(url)
        if not candidates:
            return None
        entry = candidates[0]
        return {
            "service": entry.service,
            "url": entry.url,
            "username": entry.username,
            "password": entry.password,
        }

    def save(self) -> None:
        self.updated_at = utc_now()
        payload = {
            "format": "cognitive-vault-v1",
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "protected_domains": sorted(set(self.protected_domains)),
            "entries": [asdict(entry) for entry in self.entries],
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        document = encrypt_document(payload, self._master_password)
        self.path.write_text(json.dumps(document, indent=2), encoding="utf-8")

    def public_status(self) -> dict[str, Any]:
        return {
            "path": str(self.path),
            "unlocked": True,
            "entries": len(self.entries),
            "protected_domains": sorted(set(self.protected_domains)),
            "updated_at": self.updated_at,
        }
