"""Local HTTP dashboard and extension API."""

from __future__ import annotations

import json
import mimetypes
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .decision import decide_autofill
from .fatigue import assess_fatigue, default_profile, load_profile, sample_from_dict, save_profile, update_baseline
from .models import FatigueAssessment
from .risk import assess_url
from .vault import Vault


PACKAGE_DIR = Path(__file__).resolve().parent
WEB_DIR = PACKAGE_DIR / "web_assets"
DEFAULT_DATA_DIR = Path.cwd() / "data"


class AppState:
    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or DEFAULT_DATA_DIR
        self.vault_path = self.data_dir / "vault.cvault"
        self.profile_path = self.data_dir / "fatigue_profile.json"
        self.vault: Vault | None = None
        self.profile = load_profile(self.profile_path)
        self.last_fatigue: FatigueAssessment = assess_fatigue(sample_from_dict({}), self.profile)

    def protected_domains(self) -> list[str]:
        if self.vault:
            return self.vault.protected_domains
        return ["example-bank.com", "university.edu", "github.com"]


class CognitiveVaultHandler(BaseHTTPRequestHandler):
    state: AppState
    server_version = "CognitiveVault/0.2"

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self._handle_api("GET", parsed, None)
            return
        if parsed.path == "/demo/login":
            self._send_demo_login()
            return
        self._send_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON body."}, HTTPStatus.BAD_REQUEST)
            return
        self._handle_api("POST", parsed, payload)

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"[cognitive-vault] {self.address_string()} - {fmt % args}")

    def _handle_api(self, method: str, parsed: Any, payload: dict[str, Any] | None) -> None:
        try:
            if parsed.path == "/api/status" and method == "GET":
                self._send_json(self._status())
            elif parsed.path == "/api/vault/create" and method == "POST":
                self._create_vault(payload or {})
            elif parsed.path == "/api/vault/unlock" and method == "POST":
                self._unlock_vault(payload or {})
            elif parsed.path == "/api/vault/add" and method == "POST":
                self._add_entry(payload or {})
            elif parsed.path == "/api/vault/list" and method == "GET":
                self._require_vault()
                self._send_json({"entries": self.state.vault.list_entries(masked=True)})
            elif parsed.path == "/api/risk/analyze":
                body = payload or _query_payload(parsed)
                self._analyze_risk(body)
            elif parsed.path == "/api/fatigue/baseline" and method == "POST":
                self._record_baseline(payload or {})
            elif parsed.path == "/api/fatigue/assess" and method == "POST":
                self._assess_fatigue(payload or {})
            elif parsed.path == "/api/decision" and method == "POST":
                self._decision(payload or {})
            elif parsed.path == "/api/extension/decision" and method == "POST":
                self._extension_decision(payload or {})
            elif parsed.path == "/api/extension/autofill" and method == "POST":
                self._extension_autofill(payload or {})
            else:
                self._send_json({"error": "Unknown API endpoint."}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"{type(exc).__name__}: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def _status(self) -> dict[str, Any]:
        return {
            "vault_exists": self.state.vault_path.exists(),
            "vault_unlocked": self.state.vault is not None,
            "vault": self.state.vault.public_status() if self.state.vault else None,
            "profile": asdict(self.state.profile),
            "last_fatigue": asdict(self.state.last_fatigue),
        }

    def _create_vault(self, payload: dict[str, Any]) -> None:
        master_password = str(payload.get("master_password", ""))
        domains = _domain_list(payload.get("protected_domains"))
        self.state.vault = Vault.create(self.state.vault_path, master_password, protected_domains=domains)
        self._send_json({"ok": True, "vault": self.state.vault.public_status()}, HTTPStatus.CREATED)

    def _unlock_vault(self, payload: dict[str, Any]) -> None:
        master_password = str(payload.get("master_password", ""))
        self.state.vault = Vault.open(self.state.vault_path, master_password)
        self._send_json({"ok": True, "vault": self.state.vault.public_status()})

    def _add_entry(self, payload: dict[str, Any]) -> None:
        self._require_vault()
        entry = self.state.vault.add_entry(
            service=str(payload.get("service", "")),
            url=str(payload.get("url", "")),
            username=str(payload.get("username", "")),
            password=str(payload.get("password", "")),
            notes=str(payload.get("notes", "")),
            priority=str(payload.get("priority", "normal")),
        )
        self._send_json({"ok": True, "entry": entry.masked()}, HTTPStatus.CREATED)

    def _analyze_risk(self, payload: dict[str, Any]) -> None:
        url = str(payload.get("url", ""))
        live_tls = bool(payload.get("live_tls", False))
        domains = _domain_list(payload.get("protected_domains")) or self.state.protected_domains()
        risk = assess_url(url, domains, live_tls=live_tls)
        self._send_json({"risk": _risk_to_dict(risk)})

    def _record_baseline(self, payload: dict[str, Any]) -> None:
        sample = sample_from_dict(payload.get("sample", payload))
        self.state.profile = update_baseline(self.state.profile, sample)
        save_profile(self.state.profile, self.state.profile_path)
        assessment = assess_fatigue(sample, self.state.profile)
        self.state.last_fatigue = assessment
        self._send_json({"ok": True, "profile": asdict(self.state.profile), "assessment": asdict(assessment)})

    def _assess_fatigue(self, payload: dict[str, Any]) -> None:
        sample = sample_from_dict(payload.get("sample", payload))
        assessment = assess_fatigue(sample, self.state.profile)
        self.state.last_fatigue = assessment
        self._send_json({"assessment": asdict(assessment)})

    def _decision(self, payload: dict[str, Any]) -> None:
        url = str(payload.get("url", ""))
        sample_data = payload.get("sample")
        risk = assess_url(url, self.state.protected_domains(), live_tls=bool(payload.get("live_tls", False)))
        fatigue = assess_fatigue(sample_from_dict(sample_data), self.state.profile) if sample_data else self.state.last_fatigue
        candidates = self.state.vault.find_candidates(url) if self.state.vault else []
        decision = decide_autofill(risk, fatigue, has_matching_credential=bool(candidates))
        self._send_json(
            {
                "risk": _risk_to_dict(risk),
                "fatigue": asdict(fatigue),
                "matching_credentials": len(candidates),
                "decision": asdict(decision),
            }
        )

    def _extension_decision(self, payload: dict[str, Any]) -> None:
        self._decision(payload)

    def _extension_autofill(self, payload: dict[str, Any]) -> None:
        self._require_vault()
        url = str(payload.get("url", ""))
        risk = assess_url(url, self.state.protected_domains(), live_tls=False)
        fatigue = self.state.last_fatigue
        credentials = self.state.vault.autofill_payload(url)
        decision = decide_autofill(risk, fatigue, has_matching_credential=credentials is not None)
        confirmed = bool(payload.get("confirmed", False))
        confirmation_release = (
            confirmed
            and decision.requires_confirmation
            and not decision.requires_review
            and decision.cooldown_seconds == 0
        )
        if not decision.autofill_allowed and not confirmation_release:
            self._send_json(
                {
                    "allowed": False,
                    "risk": _risk_to_dict(risk),
                    "fatigue": asdict(fatigue),
                    "decision": asdict(decision),
                },
                HTTPStatus.FORBIDDEN,
            )
            return
        self._send_json(
            {
                "allowed": True,
                "confirmed_release": confirmation_release,
                "credentials": credentials,
                "risk": _risk_to_dict(risk),
                "fatigue": asdict(fatigue),
                "decision": asdict(decision),
            }
        )

    def _require_vault(self) -> None:
        if not self.state.vault:
            raise ValueError("Vault is locked or has not been created.")

    def _send_static(self, request_path: str) -> None:
        clean = request_path.lstrip("/") or "index.html"
        target = (WEB_DIR / clean).resolve()
        if WEB_DIR not in target.parents and target != WEB_DIR:
            self._send_json({"error": "Invalid static path."}, HTTPStatus.BAD_REQUEST)
            return
        if not target.exists() or target.is_dir():
            target = WEB_DIR / "index.html"
        content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self._cors_headers()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_demo_login(self) -> None:
        html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>CognitiveVault Demo Login</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f5f7fb; color: #172033; margin: 0; display: grid; min-height: 100vh; place-items: center; }
    main { width: min(420px, calc(100vw - 32px)); background: white; border: 1px solid #d8deea; border-radius: 8px; padding: 28px; box-shadow: 0 18px 45px rgba(32, 45, 70, .10); }
    label { display: block; margin-top: 14px; font-weight: 700; }
    input { width: 100%; box-sizing: border-box; margin-top: 6px; padding: 12px; border: 1px solid #b7c1d4; border-radius: 6px; font-size: 16px; }
    button { margin-top: 18px; width: 100%; padding: 12px; border: 0; border-radius: 6px; background: #2156d9; color: white; font-weight: 700; }
  </style>
</head>
<body>
  <main>
    <h1>Demo Login</h1>
    <form>
      <label for="username">Username</label>
      <input id="username" name="username" autocomplete="username">
      <label for="password">Password</label>
      <input id="password" name="password" type="password" autocomplete="current-password">
      <button type="button">Sign in</button>
    </form>
  </main>
</body>
</html>"""
        self.send_response(HTTPStatus.OK)
        self._cors_headers()
        encoded = html.encode("utf-8")
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        data = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self._cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")


def _query_payload(parsed: Any) -> dict[str, Any]:
    query = parse_qs(parsed.query)
    return {key: values[-1] for key, values in query.items()}


def _domain_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [item.strip().lower() for item in value.replace("\n", ",").split(",") if item.strip()]
    if isinstance(value, list):
        return [str(item).strip().lower() for item in value if str(item).strip()]
    return []


def _risk_to_dict(risk: Any) -> dict[str, Any]:
    return {
        "url": risk.url,
        "hostname": risk.hostname,
        "score": risk.score,
        "tier": risk.tier,
        "model": risk.model,
        "explanation": risk.explanation,
        "features": [asdict(feature) for feature in risk.features],
    }


def make_server(host: str = "127.0.0.1", port: int = 8765, data_dir: Path | None = None) -> ThreadingHTTPServer:
    state = AppState(data_dir=data_dir)

    class BoundHandler(CognitiveVaultHandler):
        pass

    BoundHandler.state = state
    return ThreadingHTTPServer((host, port), BoundHandler)


def run_server(host: str = "127.0.0.1", port: int = 8765, data_dir: Path | None = None) -> None:
    server = make_server(host, port, data_dir=data_dir)
    print(f"CognitiveVault running at http://{host}:{port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping CognitiveVault.")
    finally:
        server.server_close()
