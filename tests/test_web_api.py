import json
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from cognitive_vault.web import CognitiveVaultHandler


class WebApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), CognitiveVaultHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def post_json(self, path, payload):
        request = urllib.request.Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))

    def test_status_endpoint(self):
        with urllib.request.urlopen(self.base_url + "/api/status", timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        self.assertTrue(data["ok"])

    def test_vault_and_decision_flow_over_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault_path = str(Path(tmp) / "web.vault.json")
            master = "demo master passphrase"

            created = self.post_json("/api/vault/init", {"vaultPath": vault_path, "masterPassword": master})
            self.assertIn("Created encrypted vault", created["message"])

            added = self.post_json(
                "/api/vault/add",
                {
                    "vaultPath": vault_path,
                    "masterPassword": master,
                    "service": "Example Bank",
                    "url": "https://example.com",
                    "username": "student@example.com",
                    "generate": True,
                },
            )
            self.assertEqual(added["entry"]["service"], "Example Bank")
            self.assertNotIn("password", added["entry"])

            decision = self.post_json(
                "/api/decision",
                {
                    "url": "http://examp1e.com/login",
                    "state": "Fatigued",
                    "knownDomains": ["example.com"],
                    "includeNetwork": False,
                },
            )
            self.assertEqual(decision["analysis"]["tier"], "Critical")
            self.assertEqual(decision["decision"]["action"], "block_and_cooldown")


if __name__ == "__main__":
    unittest.main()
