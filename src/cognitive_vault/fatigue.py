from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import mean
from typing import Any

from .util import now_iso, read_json, write_json


DEFAULT_PHRASE = "secure decisions need patience"
DEFAULT_BASELINE_PATH = Path(".cognitive_vault") / "fatigue_baseline.json"


@dataclass(frozen=True)
class TypingSample:
    phrase: str
    typed: str
    elapsed_seconds: float
    captured_at: str

    @property
    def characters_per_second(self) -> float:
        if self.elapsed_seconds <= 0:
            return 0.0
        return len(self.typed) / self.elapsed_seconds

    @property
    def typo_rate(self) -> float:
        if not self.phrase:
            return 0.0
        return _levenshtein(self.phrase, self.typed) / max(len(self.phrase), 1)

    def to_json(self) -> dict[str, Any]:
        return {
            "phrase": self.phrase,
            "elapsed_seconds": self.elapsed_seconds,
            "characters_per_second": self.characters_per_second,
            "typo_rate": self.typo_rate,
            "captured_at": self.captured_at,
        }


@dataclass(frozen=True)
class CognitiveAssessment:
    state: str
    score: int
    reasons: tuple[str, ...]
    sample: TypingSample


def load_baseline(path: Path = DEFAULT_BASELINE_PATH) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    data = read_json(path)
    samples = data.get("samples", [])
    if not isinstance(samples, list):
        return []
    return [sample for sample in samples if isinstance(sample, dict)]


def save_baseline_sample(sample: TypingSample, path: Path = DEFAULT_BASELINE_PATH) -> None:
    samples = load_baseline(path)
    samples.append(sample.to_json())
    write_json(path, {"schema": 1, "updated_at": now_iso(), "samples": samples[-30:]})


def assess_sample(sample: TypingSample, baseline: list[dict[str, Any]] | None = None) -> CognitiveAssessment:
    baseline = baseline or []
    reasons: list[str] = []
    score = 20

    if baseline:
        base_speed = mean(float(item.get("characters_per_second", 0.0)) for item in baseline)
        base_typos = mean(float(item.get("typo_rate", 0.0)) for item in baseline)
        if base_speed > 0 and sample.characters_per_second < base_speed * 0.70:
            score += 32
            reasons.append("typing speed is much lower than the local baseline")
        elif base_speed > 0 and sample.characters_per_second < base_speed * 0.85:
            score += 18
            reasons.append("typing speed is below the local baseline")
        elif base_speed > 0 and sample.characters_per_second > base_speed * 1.10 and sample.typo_rate <= base_typos + 0.03:
            score -= 10
            reasons.append("typing speed is above baseline without extra errors")

        if sample.typo_rate > base_typos + 0.12:
            score += 32
            reasons.append("typo rate is much higher than the local baseline")
        elif sample.typo_rate > base_typos + 0.06:
            score += 16
            reasons.append("typo rate is above the local baseline")
    else:
        score += 10
        reasons.append("no baseline exists yet, so confidence is limited")

    hour = datetime.now().hour
    if hour <= 5 or hour >= 23:
        score += 12
        reasons.append("assessment happened during a late-night time window")

    score = max(0, min(100, score))
    if score >= 60:
        state = "Fatigued"
    elif score <= 20:
        state = "Fresh"
    else:
        state = "Routine"
    if not reasons:
        reasons.append("current sample is close to the local baseline")
    return CognitiveAssessment(state=state, score=score, reasons=tuple(reasons), sample=sample)


def make_sample(phrase: str, typed: str, elapsed_seconds: float) -> TypingSample:
    return TypingSample(
        phrase=phrase,
        typed=typed,
        elapsed_seconds=max(0.001, float(elapsed_seconds)),
        captured_at=now_iso(),
    )


def _levenshtein(left: str, right: str) -> int:
    if left == right:
        return 0
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for i, left_char in enumerate(left, 1):
        current = [i]
        for j, right_char in enumerate(right, 1):
            insert = current[j - 1] + 1
            delete = previous[j] + 1
            replace = previous[j - 1] + (left_char != right_char)
            current.append(min(insert, delete, replace))
        previous = current
    return previous[-1]
