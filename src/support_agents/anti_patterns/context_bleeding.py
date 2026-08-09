"""Anti-pattern: Sharing context between unrelated agent sessions.

CCA Key Concept (D5): Each subagent should see ONLY the context explicitly
passed by the coordinator. This anti-pattern gives the billing agent access
to the full coordinator conversation, including other customers' data from
previous interactions.

Compare with: support_agents.agent.context_builder.build_subagent_context
which filters CaseFacts per agent type.
"""

from __future__ import annotations


def build_leaky_context(
    instruction: str,
    full_conversation_history: list[dict],
    all_case_facts: dict,
) -> str:
    """ANTI-PATTERN: Passes full coordinator context to subagent.

    Problems:
    1. Subagent sees other customers' data (privacy violation)
    2. Subagent sees coordinator's system prompt (prompt leakage)
    3. Context window fills with irrelevant history
    4. Agent may act on stale data from previous interactions
    """
    parts = [instruction]

    # BAD: dumping full conversation history
    for msg in full_conversation_history:
        parts.append(f"[{msg.get('role', 'unknown')}]: {msg.get('content', '')}")

    # BAD: including all case facts, not just relevant ones
    for key, value in all_case_facts.items():
        parts.append(f"{key}: {value}")

    return "\n\n".join(parts)
