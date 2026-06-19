from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    action: str
    severity: str
    explanation: str


def decide(risk_tier: str, cognitive_state: str) -> Decision:
    risk = risk_tier.strip().lower()
    state = cognitive_state.strip().lower()

    if risk == "critical":
        if state == "fatigued":
            return Decision(
                "block_and_cooldown",
                "critical",
                "Critical site risk combined with fatigue: block autofill and require later review.",
            )
        return Decision(
            "block_autofill",
            "critical",
            "Critical site risk: block autofill and require manual verification.",
        )

    if risk == "high":
        if state == "fatigued":
            return Decision(
                "block_and_cooldown",
                "high",
                "High site risk while fatigued: block autofill and add a cool-down period.",
            )
        return Decision(
            "manual_review",
            "high",
            "High site risk: do not autofill until the user reviews the explanation.",
        )

    if risk == "medium":
        if state == "fatigued":
            return Decision(
                "delay_and_confirm",
                "medium",
                "Medium site risk while fatigued: delay the action and ask for explicit confirmation.",
            )
        return Decision(
            "confirm_before_autofill",
            "medium",
            "Medium site risk: ask for confirmation before autofill.",
        )

    if state == "fatigued":
        return Decision(
            "confirm_before_autofill",
            "low",
            "Low site risk but fatigue detected: add light confirmation.",
        )

    return Decision(
        "allow_autofill",
        "low",
        "Low site risk and no fatigue signal: allow normal autofill.",
    )
