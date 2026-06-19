"""Decision matrix for cognitive-aware autofill control."""

from __future__ import annotations

from .models import DecisionResult, FatigueAssessment, RiskAssessment


def decide_autofill(
    risk: RiskAssessment,
    fatigue: FatigueAssessment,
    *,
    has_matching_credential: bool = True,
) -> DecisionResult:
    """Combine site risk and cognitive state into an autofill policy."""
    rationale = [
        f"Site risk is {risk.tier} ({round(risk.score * 100)}%).",
        f"User state is {fatigue.state} with {round(fatigue.confidence * 100)}% confidence.",
    ]
    if not has_matching_credential:
        return DecisionResult(
            action="no_matching_credential",
            autofill_allowed=False,
            requires_confirmation=False,
            requires_review=False,
            cooldown_seconds=0,
            rationale=rationale + ["No stored credential matched this hostname."],
        )

    matrix = {
        ("Low", "Fresh"): ("allow", True, False, False, 0),
        ("Low", "Routine"): ("allow", True, False, False, 0),
        ("Low", "Fatigued"): ("confirm_before_autofill", False, True, False, 0),
        ("Medium", "Fresh"): ("confirm_before_autofill", False, True, False, 0),
        ("Medium", "Routine"): ("confirm_before_autofill", False, True, False, 0),
        ("Medium", "Fatigued"): ("cooldown_then_confirm", False, True, False, 60),
        ("High", "Fresh"): ("confirm_with_extra_friction", False, True, False, 30),
        ("High", "Routine"): ("cooldown_then_confirm", False, True, False, 90),
        ("High", "Fatigued"): ("block_and_queue_review", False, False, True, 0),
        ("Critical", "Fresh"): ("block_and_queue_review", False, False, True, 0),
        ("Critical", "Routine"): ("block_and_queue_review", False, False, True, 0),
        ("Critical", "Fatigued"): ("block_and_queue_review", False, False, True, 0),
    }
    action, allowed, confirm, review, cooldown = matrix.get(
        (risk.tier, fatigue.state),
        ("confirm_before_autofill", False, True, False, 0),
    )
    if review:
        rationale.append("The matrix blocks autofill because either the site risk or human state is unsafe.")
    elif cooldown:
        rationale.append("The matrix adds time friction before a credential can be released.")
    elif confirm:
        rationale.append("The matrix requires an explicit confirmation before autofill.")
    else:
        rationale.append("The matrix allows autofill because both risk and cognitive signals are low.")
    return DecisionResult(
        action=action,
        autofill_allowed=allowed,
        requires_confirmation=confirm,
        requires_review=review,
        cooldown_seconds=cooldown,
        rationale=rationale,
    )
