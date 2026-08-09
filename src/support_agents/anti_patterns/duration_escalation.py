"""Anti-pattern: Escalating based on call duration or customer sentiment.

CCA Key Concept: The exam tests four valid escalation triggers:
low_confidence, retry_exhaustion, policy_gap, customer_request.

Duration and sentiment are NOT valid triggers — they lead to premature
escalation (wasting supervisor time) or delayed escalation (missing
real signals).

Compare with: support_agents.tools.escalation_tools.handle_escalate_to_human
which validates reason against EscalationReason enum.
"""

from __future__ import annotations

import json


def should_escalate_bad(
    turn_count: int,
    customer_sentiment: str,
    case_facts: dict,
) -> dict:
    """ANTI-PATTERN: Escalation based on duration and sentiment.

    Problems:
    1. turn_count > 5 triggers escalation even when agent is making progress
    2. 'angry' sentiment triggers escalation even for simple issues
    3. Ignores actual signals: was the agent unable to find a policy?
       Did it exhaust retries? Is confidence low on the next action?
    """
    if turn_count > 5:
        return {
            "should_escalate": True,
            "reason": "call_duration",  # NOT a valid reason
            "message": "Interaction has exceeded 5 turns",
        }

    if customer_sentiment in ("angry", "frustrated", "upset"):
        return {
            "should_escalate": True,
            "reason": "customer_sentiment",  # NOT a valid reason
            "message": f"Customer appears {customer_sentiment}",
        }

    return {"should_escalate": False}


def should_escalate_correct(
    confidence: float,
    retries_exhausted: bool,
    policy_gap: bool,
    customer_requested: bool,
) -> dict:
    """CORRECT: Escalation based on the four valid triggers."""
    if customer_requested:
        return {"should_escalate": True, "reason": "customer_request"}
    if confidence < 0.5:
        return {"should_escalate": True, "reason": "low_confidence"}
    if retries_exhausted:
        return {"should_escalate": True, "reason": "retry_exhaustion"}
    if policy_gap:
        return {"should_escalate": True, "reason": "policy_gap"}
    return {"should_escalate": False}
