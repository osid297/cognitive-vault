import unittest

from cognitive_vault.decision import decide
from cognitive_vault.risk import analyze_url
from cognitive_vault.vault import Credential
from cognitive_vault.web import _analysis_to_json, _decision_to_json, _entry_to_json, _split_domains


class WebHelperTests(unittest.TestCase):
    def test_split_domains_accepts_lines_and_commas(self):
        self.assertEqual(_split_domains("example.com, bank.test\nportal.edu"), ["example.com", "bank.test", "portal.edu"])

    def test_analysis_json_contains_sorted_features(self):
        analysis = analyze_url("http://examp1e.com", protected_domains=["example.com"], include_network=False)
        data = _analysis_to_json(analysis)

        self.assertEqual(data["tier"], "Critical")
        self.assertGreaterEqual(data["features"][0]["contribution"], data["features"][-1]["contribution"])

    def test_decision_json(self):
        data = _decision_to_json(decide("High", "Fatigued"))

        self.assertEqual(data["action"], "block_and_cooldown")
        self.assertEqual(data["severity"], "high")

    def test_entry_json_does_not_expose_password(self):
        entry = Credential(
            id="id-1",
            service="Example",
            url="https://example.com",
            username="student",
            password="secret",
            notes="",
            created_at="2026-01-01T00:00:00+00:00",
            updated_at="2026-01-01T00:00:00+00:00",
        )

        data = _entry_to_json(entry)

        self.assertNotIn("password", data)
        self.assertEqual(data["service"], "Example")


if __name__ == "__main__":
    unittest.main()
