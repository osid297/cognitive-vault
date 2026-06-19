"""Local aggregate cognitive-load estimator."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import FatigueAssessment, FatigueProfile, FatigueSample
from .vault import utc_now


DEFAULT_BASELINE = {
    "typing_cps": 4.2,
    "typo_rate": 0.04,
    "correction_rate": 0.05,
    "reaction_ms": 450.0,
    "mouse_jitter": 8.0,
}


def sample_from_dict(data: dict[str, float]) -> FatigueSample:
    return FatigueSample(
        typing_cps=max(0.0, float(data.get("typing_cps", DEFAULT_BASELINE["typing_cps"]))),
        typo_rate=max(0.0, float(data.get("typo_rate", DEFAULT_BASELINE["typo_rate"]))),
        correction_rate=max(0.0, float(data.get("correction_rate", DEFAULT_BASELINE["correction_rate"]))),
        reaction_ms=max(1.0, float(data.get("reaction_ms", DEFAULT_BASELINE["reaction_ms"]))),
        mouse_jitter=max(0.0, float(data.get("mouse_jitter", DEFAULT_BASELINE["mouse_jitter"]))),
    )


def default_profile() -> FatigueProfile:
    return FatigueProfile(sample_count=0, baseline=dict(DEFAULT_BASELINE), updated_at=utc_now())


def load_profile(path: str | Path) -> FatigueProfile:
    profile_path = Path(path)
    if not profile_path.exists():
        return default_profile()
    data = json.loads(profile_path.read_text(encoding="utf-8"))
    return FatigueProfile(
        sample_count=int(data.get("sample_count", 0)),
        baseline={key: float(value) for key, value in data.get("baseline", DEFAULT_BASELINE).items()},
        updated_at=data.get("updated_at", utc_now()),
    )


def save_profile(profile: FatigueProfile, path: str | Path) -> None:
    profile_path = Path(path)
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    profile_path.write_text(json.dumps(asdict(profile), indent=2), encoding="utf-8")


def update_baseline(profile: FatigueProfile, sample: FatigueSample) -> FatigueProfile:
    """Update the aggregate baseline without storing raw keystrokes or mouse paths."""
    next_count = profile.sample_count + 1
    current = dict(profile.baseline)
    sample_values = asdict(sample)
    updated = {}
    for key, old_value in current.items():
        updated[key] = old_value + (sample_values[key] - old_value) / next_count
    return FatigueProfile(sample_count=next_count, baseline=updated, updated_at=utc_now())


def assess_fatigue(sample: FatigueSample, profile: FatigueProfile | None = None) -> FatigueAssessment:
    profile = profile or default_profile()
    baseline = profile.baseline or DEFAULT_BASELINE
    sample_values = asdict(sample)
    score = 0.0
    reasons: list[str] = []

    typing_ratio = sample.typing_cps / max(0.1, baseline["typing_cps"])
    if typing_ratio < 0.70:
        score += 2.0
        reasons.append("Typing speed is far below the personal baseline.")
    elif typing_ratio < 0.85:
        score += 1.0
        reasons.append("Typing speed is moderately below the personal baseline.")
    elif typing_ratio > 1.15:
        score -= 0.5
        reasons.append("Typing speed is above the personal baseline.")

    if sample.typo_rate > max(0.10, baseline["typo_rate"] * 1.8):
        score += 2.0
        reasons.append("Error rate is elevated.")
    elif sample.typo_rate > max(0.07, baseline["typo_rate"] * 1.4):
        score += 1.0
        reasons.append("Error rate is slightly elevated.")

    if sample.correction_rate > max(0.10, baseline["correction_rate"] * 1.8):
        score += 1.0
        reasons.append("Correction/backspace behavior is above baseline.")

    reaction_ratio = sample.reaction_ms / max(1.0, baseline["reaction_ms"])
    if reaction_ratio > 1.60:
        score += 2.0
        reasons.append("Reaction latency is much slower than baseline.")
    elif reaction_ratio > 1.25:
        score += 1.0
        reasons.append("Reaction latency is slower than baseline.")
    elif reaction_ratio < 0.85:
        score -= 0.5
        reasons.append("Reaction latency is faster than baseline.")

    jitter_ratio = sample.mouse_jitter / max(0.1, baseline["mouse_jitter"])
    if jitter_ratio > 1.80:
        score += 1.0
        reasons.append("Mouse jitter is high compared with baseline.")

    if score >= 3.0:
        state = "Fatigued"
    elif score <= -0.5:
        state = "Fresh"
    else:
        state = "Routine"
    confidence = min(0.95, max(0.45, 0.50 + abs(score) * 0.12))
    if not reasons:
        reasons.append("Current behavior is close to the baseline.")
    return FatigueAssessment(
        state=state,
        confidence=round(confidence, 2),
        score=round(score, 2),
        reasons=reasons,
        sample={key: round(value, 4) for key, value in sample_values.items()},
        baseline={key: round(value, 4) for key, value in baseline.items()},
    )
