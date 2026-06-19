"""Shared dataclasses for the CognitiveVault prototype."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def public_dict(value: Any) -> dict[str, Any]:
    """Return a JSON-safe dictionary for dataclasses and simple objects."""
    if hasattr(value, "__dataclass_fields__"):
        return asdict(value)
    if isinstance(value, dict):
        return value
    raise TypeError(f"Cannot convert {type(value)!r} to a public dict")


@dataclass(slots=True)
class VaultEntry:
    id: str
    service: str
    url: str
    username: str
    password: str
    notes: str
    priority: str
    created_at: str
    updated_at: str

    def masked(self) -> dict[str, Any]:
        data = asdict(self)
        data["password"] = "*" * min(12, max(8, len(self.password)))
        return data


@dataclass(slots=True)
class RiskFeature:
    key: str
    label: str
    value: float
    weight: float
    contribution: float
    evidence: str


@dataclass(slots=True)
class RiskAssessment:
    url: str
    hostname: str
    score: float
    tier: str
    features: list[RiskFeature]
    explanation: list[str]
    model: str = "transparent-linear-v1"


@dataclass(slots=True)
class FatigueSample:
    typing_cps: float
    typo_rate: float
    correction_rate: float
    reaction_ms: float
    mouse_jitter: float


@dataclass(slots=True)
class FatigueProfile:
    sample_count: int
    baseline: dict[str, float]
    updated_at: str


@dataclass(slots=True)
class FatigueAssessment:
    state: str
    confidence: float
    score: float
    reasons: list[str] = field(default_factory=list)
    sample: dict[str, float] = field(default_factory=dict)
    baseline: dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class DecisionResult:
    action: str
    autofill_allowed: bool
    requires_confirmation: bool
    requires_review: bool
    cooldown_seconds: int
    rationale: list[str]

