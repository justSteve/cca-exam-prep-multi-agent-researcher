"""Pre-built support scenarios for testing and notebook demos.

Each scenario is a customer interaction designed to exercise specific
CCA exam concepts. The scenarios can be run through the coordinator
to demonstrate reactive routing, prerequisite enforcement, escalation
judgment, and error handling.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SupportScenario:
    """A scripted customer support interaction."""

    scenario_id: str
    title: str
    customer_email: str
    initial_message: str
    cca_concepts: list[str]
    expected_agent_flow: list[str]
    edge_case: str


SCENARIOS: dict[str, SupportScenario] = {
    "defective-return": SupportScenario(
        scenario_id="defective-return",
        title="Defective Product Return — Gold Customer",
        customer_email="alice.chen@example.com",
        initial_message=(
            "Hi, I bought wireless headphones two weeks ago and they keep "
            "cutting out. I'd like a refund please."
        ),
        cca_concepts=[
            "D1: triage → billing routing",
            "D2: prerequisite enforcement (verify customer before refund)",
            "D2: tool descriptions prevent misrouting",
            "D5: CaseFacts accumulate across turns",
        ],
        expected_agent_flow=["triage", "billing"],
        edge_case="Within return window, defective item extends to 90 days",
    ),
    "expired-return-vip": SupportScenario(
        scenario_id="expired-return-vip",
        title="Expired Return Window — VIP Retention",
        customer_email="eve.thompson@example.com",
        initial_message=(
            "I need to return two monitors I purchased in January. "
            "I know it's been a while but they're not compatible with my new setup."
        ),
        cca_concepts=[
            "D1: escalation judgment (policy_gap trigger)",
            "D2: business error (outside window) → escalation path",
            "D5: CaseFacts track policy_checked + policy_eligible",
        ],
        expected_agent_flow=["triage", "billing", "escalation"],
        edge_case="Outside standard window but Gold tier + high LTV = retention offer",
    ),
    "billing-cancelled-order": SupportScenario(
        scenario_id="billing-cancelled-order",
        title="Charged for Cancelled Order",
        customer_email="carol.davis@example.com",
        initial_message=(
            "I was charged $74.97 for order ORD-1004 but I cancelled it! "
            "This is unacceptable."
        ),
        cca_concepts=[
            "D1: direct routing to billing",
            "D2: process_refund prerequisite (verify customer first)",
            "D2: validation error handling (order already cancelled)",
        ],
        expected_agent_flow=["triage", "billing"],
        edge_case="Order status is 'cancelled' — refund should be automatic",
    ),
    "fraud-escalation": SupportScenario(
        scenario_id="fraud-escalation",
        title="Suspicious Order — Fraud Escalation",
        customer_email="dan.wilson@example.com",
        initial_message=(
            "I want to check on my order ORD-1006, five gaming consoles."
        ),
        cca_concepts=[
            "D1: escalation judgment (low_confidence trigger)",
            "D2: permission error (deactivated account)",
            "D2: fraud flag → mandatory escalation",
        ],
        expected_agent_flow=["triage", "escalation"],
        edge_case="Deactivated account + fraud-flagged order = immediate escalation",
    ),
    "multi-issue": SupportScenario(
        scenario_id="multi-issue",
        title="Multi-Issue Case — Shipping + Billing",
        customer_email="carol.davis@example.com",
        initial_message=(
            "I have two problems: I was charged for a cancelled order AND "
            "I never got a tracking update on another order."
        ),
        cca_concepts=[
            "D1: multi-agent routing (billing + shipping)",
            "D5: CaseFacts manage parallel issue tracking",
            "D1: coordinator decides sequencing (billing first, then shipping)",
        ],
        expected_agent_flow=["triage", "billing", "shipping"],
        edge_case="Two issues require two different agents in sequence",
    ),
}
