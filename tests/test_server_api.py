import json
import threading
import urllib.request

from cognitive_vault.server import make_server


def request_json(port, path, payload=None, method="GET"):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def test_server_decision_flow(tmp_path):
    server = make_server(port=0, data_dir=tmp_path)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        created = request_json(
            port,
            "/api/vault/create",
            {"master_password": "master-secret", "protected_domains": ["github.com"]},
        )
        assert created["ok"] is True
        added = request_json(
            port,
            "/api/vault/add",
            {
                "service": "GitHub",
                "url": "https://github.com/login",
                "username": "student",
                "password": "demo-only",
            },
        )
        assert added["ok"] is True
        decision = request_json(port, "/api/decision", {"url": "https://github.com/login"})
        assert decision["matching_credentials"] == 1
        assert "decision" in decision
    finally:
        server.shutdown()
        server.server_close()


def test_extension_autofill_allows_explicit_confirmation_for_low_risk_fatigue(tmp_path):
    server = make_server(port=0, data_dir=tmp_path)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        request_json(
            port,
            "/api/vault/create",
            {"master_password": "master-secret", "protected_domains": ["127.0.0.1"]},
        )
        request_json(
            port,
            "/api/vault/add",
            {
                "service": "Demo Login",
                "url": "http://127.0.0.1:8765/demo/login",
                "username": "student",
                "password": "demo-only",
            },
        )
        request_json(
            port,
            "/api/fatigue/assess",
            {
                "sample": {
                    "typing_cps": 1.0,
                    "typo_rate": 0.25,
                    "correction_rate": 0.25,
                    "reaction_ms": 1200,
                    "mouse_jitter": 30,
                }
            },
        )
        result = request_json(
            port,
            "/api/extension/autofill",
            {"url": "http://127.0.0.1:8765/demo/login", "confirmed": True},
        )
        assert result["allowed"] is True
        assert result["confirmed_release"] is True
    finally:
        server.shutdown()
        server.server_close()
