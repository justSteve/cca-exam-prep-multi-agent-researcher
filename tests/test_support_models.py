"""Tests for support scenario Pydantic models."""

from support_agents.models.support import (
    CaseFacts,
    CustomerRecord,
    CustomerTier,
    EscalationReason,
    EscalationRecord,
    IssueCategory,
    OrderItem,
    OrderRecord,
    ReturnPolicy,
    SupportResolution,
    SupportTicket,
)


def test_case_facts_defaults():
    facts = CaseFacts()
    assert not facts.customer_verified
    assert facts.customer_id is None
    assert facts.turn_count == 0
    assert facts.agent_actions == []


def test_case_facts_accumulation():
    facts = CaseFacts()
    facts.customer_verified = True
    facts.customer_id = "CUST-001"
    facts.customer_tier = CustomerTier.GOLD
    facts.turn_count = 3
    assert facts.customer_verified
    assert facts.customer_tier == CustomerTier.GOLD


def test_customer_record():
    c = CustomerRecord(
        customer_id="CUST-001",
        name="Alice",
        email="alice@example.com",
        tier=CustomerTier.GOLD,
    )
    assert c.account_active is True
    assert c.lifetime_value == 0.0


def test_order_record_with_items():
    order = OrderRecord(
        order_id="ORD-1001",
        customer_id="CUST-001",
        items=[OrderItem(item_id="A", name="Widget", quantity=2, price=10.0)],
        total=20.0,
        status="delivered",
    )
    assert len(order.items) == 1
    assert order.items[0].price == 10.0


def test_escalation_reason_enum():
    assert EscalationReason.LOW_CONFIDENCE == "low_confidence"
    assert EscalationReason.CUSTOMER_REQUEST == "customer_request"
    valid = {r.value for r in EscalationReason}
    assert "call_duration" not in valid
    assert "customer_sentiment" not in valid


def test_issue_category_enum():
    assert IssueCategory.BILLING == "billing"
    assert IssueCategory.SHIPPING == "shipping"


def test_support_resolution():
    res = SupportResolution(
        ticket_id="TKT-001",
        customer_id="CUST-001",
        category=IssueCategory.BILLING,
        resolution_type="resolved",
        actions_taken=["triage: verify customer", "billing: process refund"],
    )
    assert len(res.actions_taken) == 2
    assert res.escalation is None


def test_return_policy():
    pol = ReturnPolicy(
        policy_id="POL-1",
        category="electronics",
        window_days=30,
        conditions=["unused", "receipt"],
    )
    assert pol.refund_type == "original_payment"
