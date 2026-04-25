"""Explicit context passing for support subagents.

Same isolation principle as Research: subagents receive ONLY what the
coordinator explicitly passes. The key addition for support is CaseFacts
filtering — the coordinator selects which verified facts are relevant
for the current agent, not the full CaseFacts block.

CCA Key Concept (D5): This is the dynamic filtering principle from
Tool Calling 2.0 applied to agent context. Raw CRM data never enters
the subagent's context window — only verified, structured facts.
"""

from __future__ import annotations

from support_agents.models.support import CaseFacts


def build_subagent_context(
    instruction: str,
    case_facts: CaseFacts,
    agent_type: str,
    additional_context: str = "",
) -> str:
    """Build the ONLY context a support subagent sees.

    The subagent receives:
    - instruction (what to do this turn)
    - Relevant CaseFacts (filtered by agent type)
    - Additional context (coordinator's explicit notes)

    The subagent does NOT receive:
    - Full conversation history
    - Coordinator's system prompt
    - Other subagents' raw results
    - CaseFacts fields irrelevant to its role

    Returns:
        A plain string — the complete context for the subagent.
    """
    parts: list[str] = []

    parts.append(f"## Task\n{instruction}")

    # Filter CaseFacts to only fields relevant for this agent type
    relevant_facts = _filter_facts_for_agent(case_facts, agent_type)
    if relevant_facts:
        parts.append(f"## Verified Case Facts\n{relevant_facts}")

    if additional_context:
        parts.append(f"## Additional Context\n{additional_context}")

    return "\n\n".join(parts)


def _filter_facts_for_agent(case_facts: CaseFacts, agent_type: str) -> str:
    """Return only the CaseFacts fields relevant for the given agent type.

    Triage sees: nothing (it creates the initial facts)
    Billing sees: customer info, order info, policy status
    Shipping sees: customer info, order info
    Escalation sees: everything accumulated so far
    """
    lines: list[str] = []

    if agent_type == "triage":
        # Triage is the entry point — it creates facts, doesn't consume them
        if case_facts.customer_id:
            lines.append(f"- Customer already identified: {case_facts.customer_id}")
        return "\n".join(lines)

    # All other agents need customer identity
    if case_facts.customer_verified and case_facts.customer_id:
        lines.append(f"- Customer: {case_facts.customer_id} (verified)")
        if case_facts.customer_tier:
            lines.append(f"- Customer tier: {case_facts.customer_tier}")

    if agent_type in ("billing", "shipping", "escalation"):
        if case_facts.order_id:
            lines.append(f"- Order: {case_facts.order_id}")
        if case_facts.order_status:
            lines.append(f"- Order status: {case_facts.order_status}")

    if agent_type in ("billing", "escalation"):
        if case_facts.policy_checked:
            lines.append(f"- Policy checked: eligible={case_facts.policy_eligible}")
        if case_facts.refund_processed:
            lines.append("- Refund already processed")

    if agent_type == "escalation":
        lines.append(f"- Issue category: {case_facts.issue_category}")
        lines.append(f"- Turn count: {case_facts.turn_count}")
        if case_facts.agent_actions:
            lines.append(f"- Actions taken: {', '.join(case_facts.agent_actions)}")

    return "\n".join(lines)
