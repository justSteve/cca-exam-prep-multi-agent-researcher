"""Reactive hub-and-spoke coordinator — the centerpiece of Customer Support.

The coordinator follows a PER-TURN reactive flow:
1. RECEIVE  — Customer message arrives
2. ASSESS   — Evaluate CaseFacts to determine next action
3. ROUTE    — Delegate to the appropriate specialized agent
4. EXECUTE  — Subagent runs with scoped context and tools
5. UPDATE   — Accumulate results into CaseFacts
6. DECIDE   — Loop back to ASSESS or resolve the case

CCA Key Contrast with Research:
- Research: decomposes upfront → sorts waves → delegates batch → synthesizes
- Support: receives per-turn → assesses state → routes one action → accumulates

This distinction is the core D1 concept: both are hub-and-spoke, but the
coordinator's decision pattern differs based on the problem domain.
"""

from __future__ import annotations

from support_agents.agent.agent_loop import AgentResult, run_agent_loop
from support_agents.agent.context_builder import build_subagent_context
from support_agents.agent.subagents import SUBAGENT_CONFIGS
from support_agents.models.support import (
    CaseFacts,
    EscalationRecord,
    EscalationReason,
    IssueCategory,
    SupportResolution,
)
from support_agents.services.container import ServiceContainer


def run_support_coordinator(
    client: object,
    services: ServiceContainer,
    customer_message: str,
    model: str = "claude-sonnet-4-6",
    max_turns: int = 10,
) -> SupportResolution:
    """Execute the reactive support coordinator loop.

    Unlike Research's run_coordinator which takes pre-decomposed SubTasks,
    this takes a raw customer message and routes through agents per-turn.
    """
    case_facts = CaseFacts()
    actions_taken: list[str] = []

    for turn in range(max_turns):
        case_facts.turn_count = turn + 1

        # ASSESS: determine next action based on current state
        next_action = assess_next_action(case_facts, customer_message, services)

        if next_action["action"] == "resolve":
            return _build_resolution(
                case_facts, actions_taken, next_action.get("resolution_type", "resolved")
            )

        agent_type = next_action["agent"]
        instruction = next_action["instruction"]

        # ROUTE + EXECUTE: delegate to specialized agent
        config = SUBAGENT_CONFIGS.get(agent_type)
        if config is None:
            actions_taken.append(f"ERROR: unknown agent {agent_type}")
            continue

        context = build_subagent_context(
            instruction=instruction,
            case_facts=case_facts,
            agent_type=agent_type,
            additional_context=next_action.get("context", ""),
        )

        result = run_agent_loop(
            client=client,
            services=services,
            user_message=context,
            system_prompt=config.system_prompt,
            tools=config.tools,
            agent_type=agent_type,
            model=model,
        )

        # UPDATE: accumulate results into CaseFacts
        case_facts = update_case_facts(case_facts, result, agent_type, next_action)
        actions_taken.append(f"{agent_type}: {instruction}")
        case_facts.agent_actions = list(actions_taken)

    return _build_resolution(case_facts, actions_taken, "resolved")


def assess_next_action(
    case_facts: CaseFacts,
    customer_message: str,
    services: ServiceContainer,
) -> dict:
    """Determine the next action based on current CaseFacts.

    This is the reactive decision engine. Each call evaluates the
    accumulated state and returns exactly one action to take.
    """
    # Always verify customer first
    if not case_facts.customer_verified:
        return {
            "action": "delegate",
            "agent": "triage",
            "instruction": f"Look up and verify this customer. Their message: {customer_message}",
            "context": customer_message,
        }

    # Check for fraud/deactivated account → immediate escalation
    if case_facts.customer_id:
        customer = services.crm.get_customer(case_facts.customer_id)
        if customer and not customer.account_active:
            return {
                "action": "delegate",
                "agent": "escalation",
                "instruction": "Account is deactivated. Review case and escalate.",
                "context": f"Deactivated account for {case_facts.customer_id}",
            }

        orders = services.orders.get_customer_orders(case_facts.customer_id)
        if any(services.orders.is_fraud_flagged(o.order_id) for o in orders):
            return {
                "action": "delegate",
                "agent": "escalation",
                "instruction": "Fraud flag detected on customer orders. Escalate immediately.",
                "context": f"Fraud-flagged order for {case_facts.customer_id}",
            }

    # Classify if not yet done
    if not case_facts.issue_category:
        return {
            "action": "delegate",
            "agent": "triage",
            "instruction": f"Classify this issue: {customer_message}",
            "context": customer_message,
        }

    # Route based on category
    if case_facts.issue_category in (IssueCategory.BILLING, IssueCategory.RETURNS):
        if not case_facts.policy_checked:
            return {
                "action": "delegate",
                "agent": "billing",
                "instruction": "Check return eligibility for the customer's order.",
            }
        if case_facts.policy_eligible and not case_facts.refund_processed:
            return {
                "action": "delegate",
                "agent": "billing",
                "instruction": "Process the refund for the eligible order.",
            }
        if not case_facts.policy_eligible and not case_facts.escalated:
            if case_facts.customer_tier in ("gold", "silver"):
                return {
                    "action": "delegate",
                    "agent": "escalation",
                    "instruction": "Customer is outside return window but high-value. Review for retention offer.",
                }
            return {"action": "resolve", "resolution_type": "resolved"}

    elif case_facts.issue_category == IssueCategory.SHIPPING:
        if not case_facts.order_found:
            return {
                "action": "delegate",
                "agent": "shipping",
                "instruction": "Track the customer's order and report delivery status.",
            }
        return {"action": "resolve", "resolution_type": "resolved"}

    # Default: resolve
    return {"action": "resolve", "resolution_type": "resolved"}


def update_case_facts(
    case_facts: CaseFacts,
    result: AgentResult,
    agent_type: str,
    action: dict,
) -> CaseFacts:
    """Update CaseFacts based on subagent result.

    The coordinator interprets the agent's output and updates only
    the relevant fields. This is a deterministic mapping, not an
    LLM interpretation — another instance of "code for determinism,
    LLM for judgment."
    """
    import json

    content = result.content

    if agent_type == "triage":
        if "customer_id" in content.lower() or "verified" in content.lower():
            case_facts.customer_verified = True
        if "category" in content.lower():
            for cat in IssueCategory:
                if cat.value in content.lower():
                    case_facts.issue_category = cat
                    break

    elif agent_type == "billing":
        if "eligible" in content.lower():
            case_facts.policy_checked = True
            case_facts.policy_eligible = "eligible" in content.lower() and "not eligible" not in content.lower()
        if "refund_processed" in content.lower() or "refund" in content.lower():
            if "success" in content.lower():
                case_facts.refund_processed = True

    elif agent_type == "shipping":
        if "tracking" in content.lower() or "status" in content.lower():
            case_facts.order_found = True

    elif agent_type == "escalation":
        case_facts.escalated = True

    return case_facts


def _build_resolution(
    case_facts: CaseFacts,
    actions_taken: list[str],
    resolution_type: str,
) -> SupportResolution:
    """Build the final SupportResolution from accumulated state."""
    escalation = None
    if case_facts.escalated and case_facts.escalation_reason:
        escalation = EscalationRecord(
            ticket_id="",
            reason=EscalationReason(case_facts.escalation_reason),
            context="; ".join(actions_taken),
        )

    return SupportResolution(
        ticket_id="",
        customer_id=case_facts.customer_id or "",
        category=case_facts.issue_category or IssueCategory.GENERAL,
        resolution_type=resolution_type,
        actions_taken=actions_taken,
        case_facts=case_facts,
        escalation=escalation,
    )
