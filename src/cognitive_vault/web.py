from __future__ import annotations

import argparse
import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from . import __version__
from .decision import Decision, decide
from .fatigue import DEFAULT_BASELINE_PATH, CognitiveAssessment, assess_sample, load_baseline, make_sample, save_baseline_sample
from .risk import RiskAnalysis, analyze_url
from .vault import Credential, Vault, generate_password


ASSET_DIR = Path(__file__).with_name("web_assets")
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765


class WebApiError(ValueError):
    pass


class CognitiveVaultHandler(BaseHTTPRequestHandler):
    server_version = "CognitiveVaultHTTP/0.1"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._serve_asset("index.html")
            return
        if parsed.path == "/api/status":
            self._send_json({"ok": True, "version": __version__})
            return
        if parsed.path.startswith("/static/"):
            self._serve_asset(parsed.path.removeprefix("/static/"))
            return
        self._send_json({"error": "Not found"}, status=404)

    def do_POST(self) -> None:
        try:
            data = self._read_json()
            parsed = urlparse(self.path)
            response = self._route_post(parsed.path, data)
            self._send_json(response)
        except WebApiError as exc:
            self._send_json({"error": str(exc)}, status=400)
        except Exception as exc:
            self._send_json({"error": str(exc)}, status=500)

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}", file=sys.stderr)

    def _route_post(self, path: str, data: dict[str, Any]) -> dict[str, Any]:
        if path == "/api/vault/init":
            vault_path = _vault_path(data)
            master_password = _required_text(data, "masterPassword")
            Vault.create(vault_path, master_password)
            return {"message": f"Created encrypted vault at {vault_path}", "path": str(vault_path)}

        if path == "/api/vault/add":
            vault = _open_vault_from_request(data)
            password = str(data.get("password", ""))
            generated = False
            if bool(data.get("generate")):
                password = generate_password()
                generated = True
            credential = vault.add(
                service=_required_text(data, "service"),
                url=_required_text(data, "url"),
                username=_required_text(data, "username"),
                password=password or _required_text(data, "password"),
                notes=str(data.get("notes", "")),
            )
            response = {"message": f"Added {credential.service}", "entry": _entry_to_json(credential)}
            if generated:
                response["generatedPassword"] = password
            return response

        if path == "/api/vault/list":
            vault = _open_vault_from_request(data)
            return {
                "entries": [_entry_to_json(entry) for entry in vault.list_entries()],
                "protectedDomains": vault.protected_domains(),
            }

        if path == "/api/risk/analyze":
            analysis = _analyze_from_request(data)
            return {"analysis": _analysis_to_json(analysis)}

        if path == "/api/decision":
            analysis = _analyze_from_request(data)
            outcome = decide(analysis.tier, _required_text(data, "state"))
            return {"analysis": _analysis_to_json(analysis), "decision": _decision_to_json(outcome)}

        if path == "/api/fatigue/calibrate":
            sample = make_sample(
                _required_text(data, "phrase"),
                _required_text(data, "typed"),
                float(data.get("elapsedSeconds", 0.0)),
            )
            baseline_path = Path(str(data.get("baselinePath") or DEFAULT_BASELINE_PATH))
            save_baseline_sample(sample, baseline_path)
            return {
                "message": "Saved baseline sample",
                "sample": {
                    "charactersPerSecond": sample.characters_per_second,
                    "typoRate": sample.typo_rate,
                },
                "baselinePath": str(baseline_path),
            }

        if path == "/api/fatigue/assess":
            sample = make_sample(
                _required_text(data, "phrase"),
                _required_text(data, "typed"),
                float(data.get("elapsedSeconds", 0.0)),
            )
            baseline_path = Path(str(data.get("baselinePath") or DEFAULT_BASELINE_PATH))
            assessment = assess_sample(sample, load_baseline(baseline_path))
            return {"assessment": _assessment_to_json(assessment), "baselinePath": str(baseline_path)}

        raise WebApiError("Unknown API endpoint")

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("content-length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise WebApiError("Request body must be valid JSON") from exc
        if not isinstance(data, dict):
            raise WebApiError("Request body must be a JSON object")
        return data

    def _serve_asset(self, name: str) -> None:
        requested = (ASSET_DIR / name).resolve()
        asset_root = ASSET_DIR.resolve()
        try:
            requested.relative_to(asset_root)
        except ValueError:
            self._send_json({"error": "Asset not found"}, status=404)
            return
        if not requested.is_file():
            self._send_json({"error": "Asset not found"}, status=404)
            return
        content_type = mimetypes.guess_type(str(requested))[0] or "application/octet-stream"
        body = requested.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the local CognitiveVault web UI.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), CognitiveVaultHandler)
    url = f"http://{args.host}:{args.port}/"
    print(f"CognitiveVault UI running at {url}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping CognitiveVault UI.")
    finally:
        server.server_close()
    return 0


def _required_text(data: dict[str, Any], key: str) -> str:
    value = str(data.get(key, "")).strip()
    if not value:
        raise WebApiError(f"{key} is required")
    return value


def _vault_path(data: dict[str, Any]) -> Path:
    return Path(str(data.get("vaultPath") or "cognitive.vault.json"))


def _open_vault_from_request(data: dict[str, Any]) -> Vault:
    return Vault.open(_vault_path(data), _required_text(data, "masterPassword"))


def _known_domains_from_request(data: dict[str, Any]) -> list[str]:
    domains = _split_domains(data.get("knownDomains", []))
    if bool(data.get("includeVaultDomains")):
        vault = _open_vault_from_request(data)
        domains.extend(vault.protected_domains())
    return sorted(set(domain for domain in domains if domain))


def _split_domains(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value)
    normalized = text.replace(",", "\n")
    return [line.strip() for line in normalized.splitlines() if line.strip()]


def _analyze_from_request(data: dict[str, Any]) -> RiskAnalysis:
    return analyze_url(
        _required_text(data, "url"),
        protected_domains=_known_domains_from_request(data),
        include_network=bool(data.get("includeNetwork")),
    )


def _entry_to_json(entry: Credential) -> dict[str, str]:
    return {
        "id": entry.id,
        "service": entry.service,
        "url": entry.url,
        "username": entry.username,
        "notes": entry.notes,
        "createdAt": entry.created_at,
        "updatedAt": entry.updated_at,
    }


def _analysis_to_json(analysis: RiskAnalysis) -> dict[str, Any]:
    return {
        "url": analysis.url,
        "host": analysis.host,
        "score": analysis.score,
        "tier": analysis.tier,
        "features": [
            {
                "name": feature.name,
                "value": feature.value,
                "contribution": feature.contribution,
                "explanation": feature.explanation,
            }
            for feature in sorted(analysis.features, key=lambda item: item.contribution, reverse=True)
        ],
    }


def _decision_to_json(outcome: Decision) -> dict[str, str]:
    return {
        "action": outcome.action,
        "severity": outcome.severity,
        "explanation": outcome.explanation,
    }


def _assessment_to_json(assessment: CognitiveAssessment) -> dict[str, Any]:
    return {
        "state": assessment.state,
        "score": assessment.score,
        "reasons": list(assessment.reasons),
        "charactersPerSecond": assessment.sample.characters_per_second,
        "typoRate": assessment.sample.typo_rate,
    }


if __name__ == "__main__":
    raise SystemExit(main())
