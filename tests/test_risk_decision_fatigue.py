import unittest

from cognitive_vault.decision import decide
from cognitive_vault.fatigue import assess_sample, make_sample
from cognitive_vault.risk import analyze_url


class RiskDecisionFatigueTests(unittest.TestCase):
    def test_similarity_to_protected_domain_raises_risk(self):
        analysis = analyze_url(
            "http://examp1e.com/login",
            protected_domains=["example.com"],
            include_network=False,
        )

        self.assertIn(analysis.tier, {"High", "Critical"})
        self.assertTrue(any(feature.name == "protected_domain_similarity" for feature in analysis.features))

    def test_normal_https_domain_is_low_without_network(self):
        analysis = analyze_url("https://example.com", include_network=False)

        self.assertEqual(analysis.tier, "Low")

    def test_decision_blocks_high_risk_when_fatigued(self):
        outcome = decide("High", "Fatigued")

        self.assertEqual(outcome.action, "block_and_cooldown")

    def test_fatigue_assessment_uses_baseline(self):
        baseline = [
            {
                "characters_per_second": 6.0,
                "typo_rate": 0.0,
            }
        ]
        sample = make_sample("secure decisions need patience", "secure decisionz need patien", 12.0)
        assessment = assess_sample(sample, baseline)

        self.assertEqual(assessment.state, "Fatigued")


if __name__ == "__main__":
    unittest.main()
