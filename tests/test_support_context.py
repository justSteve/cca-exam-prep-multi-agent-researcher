"""Tests for support scenario context isolation.

CCA Key Concept (D5): Subagents only see explicitly passed context.
The context builder filters CaseFacts by agent type.
"""

from support_agents.agent.context_builder import build_subagent_context
from support_agents.models.support import CaseFacts, CustomerTier, IssueCategory


def _full_case_facts() -> CaseFacts:
    return CaseFacts(
        customer_verified=True,
        customer_id="CUST-001",
        customer_tier=CustomerTier.GOLD,
        order_found=True,
        order_id="ORD-1001",
        order_status="delivered",
        issue_category=IssueCategory.RETURNS,
        policy_checked=True,
        policy_eligible=False,
        turn_count=5,
        agent_actions=["triage: verify", "billing: check eligibility"],
    )


def test_triage_sees_minimal_context():
    """Triage creates facts; it shouldn't see the full state."""
    facts = _full_case_facts()
    ctx = build_subagent_context("Verify customer", facts, "triage")
    assert "CUST-001" in ctx
    assert "policy" not in ctx.lower()
    assert "actions taken" not in ctx.lower()


def test_billing_sees_customer_and_policy():
    facts = _full_case_facts()
    ctx = build_subagent_context("Process refund", facts, "billing")
    assert "CUST-001" in ctx
    assert "gold" in ctx.lower()
    assert "eligible" in ctx.lower()


def test_billing_does_not_see_turn_count():
    facts = _full_case_facts()
    ctx = build_subagent_context("Check eligibility", facts, "billing")
    assert "turn" not in ctx.lower()
    assert "actions taken" not in ctx.lower()


def test_shipping_sees_order_but_not_policy():
    facts = _full_case_facts()
    ctx = build_subagent_context("Track order", facts, "shipping")
    assert "ORD-1001" in ctx
    assert "policy" not in ctx.lower()


def test_escalation_sees_everything():
    facts = _full_case_facts()
    ctx = build_subagent_context("Review for exception", facts, "escalation")
    assert "CUST-001" in ctx
    assert "ORD-1001" in ctx
    assert "returns" in ctx.lower()
    assert "triage: verify" in ctx


def test_empty_facts_still_work():
    facts = CaseFacts()
    ctx = build_subagent_context("Start triage", facts, "triage")
    assert "## Task" in ctx
    assert "Start triage" in ctx


def test_additional_context_included():
    facts = CaseFacts(customer_verified=True, customer_id="CUST-001")
    ctx = build_subagent_context(
        "Check something", facts, "billing",
        additional_context="Customer mentioned defective product",
    )
    assert "defective product" in ctx
