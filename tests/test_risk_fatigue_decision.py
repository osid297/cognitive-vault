from cognitive_vault.decision import decide_autofill
from cognitive_vault.fatigue import assess_fatigue, default_profile, sample_from_dict
from cognitive_vault.risk import assess_url


def test_typosquat_scores_higher_than_known_domain():
    trusted = assess_url("https://github.com/login", ["github.com"])
    suspicious = assess_url("https://githab.com/login", ["github.com"])
    assert trusted.score < suspicious.score
    assert suspicious.tier in {"High", "Critical"}
    assert any(feature.key == "typosquat_similarity" and feature.contribution > 0 for feature in suspicious.features)


def test_loopback_demo_page_is_not_treated_as_internet_ip():
    local_demo = assess_url("http://127.0.0.1:8765/demo/login", ["127.0.0.1"])
    assert local_demo.tier == "Low"
    assert all(feature.key != "ip_literal" or feature.contribution == 0 for feature in local_demo.features)


def test_fatigued_user_on_high_risk_site_is_blocked():
    risk = assess_url("http://github-login-secure.xyz/login", ["github.com"])
    fatigue = assess_fatigue(
        sample_from_dict(
            {
                "typing_cps": 1.1,
                "typo_rate": 0.22,
                "correction_rate": 0.28,
                "reaction_ms": 1200,
                "mouse_jitter": 25,
            }
        ),
        default_profile(),
    )
    decision = decide_autofill(risk, fatigue, has_matching_credential=True)
    assert fatigue.state == "Fatigued"
    assert decision.autofill_allowed is False
    assert decision.requires_review is True
