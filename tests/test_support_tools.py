"""Tests for support scenario tool handlers.

Tests the dispatch registry, prerequisite enforcement, error categories,
and escalation validation — all CCA exam concepts.
"""

import json

import pytest

from support_agents.services.container import ServiceContainer
from support_agents.services.crm import CRMService
from support_agents.services.order_system import OrderService
from support_agents.services.policy_engine import PolicyEngine
from support_agents.services.ticket_system import TicketService
from support_agents.tools.handlers import dispatch


@pytest.fixture
def services():
    return ServiceContainer(
        crm=CRMService(),
        orders=OrderService(),
        policy=PolicyEngine(),
        tickets=TicketService(),
    )


class TestDispatch:
    def test_unknown_agent(self, services):
        result = json.loads(dispatch("unknown", "any", {}, services))
        assert result["status"] == "error"
        assert result["error_type"] == "invalid_input"

    def test_unknown_tool(self, services):
        result = json.loads(dispatch("triage", "nonexistent", {}, services))
        assert result["status"] == "error"

    def test_valid_dispatch(self, services):
        result = json.loads(dispatch(
            "triage", "lookup_customer",
            {"email": "alice.chen@example.com"}, services,
        ))
        assert result["status"] == "success"
        assert result["customer"]["tier"] == "gold"


class TestTriageTools:
    def test_lookup_by_email(self, services):
        result = json.loads(dispatch(
            "triage", "lookup_customer",
            {"email": "alice.chen@example.com"}, services,
        ))
        assert result["status"] == "success"
        assert result["customer"]["customer_id"] == "CUST-001"

    def test_lookup_not_found(self, services):
        result = json.loads(dispatch(
            "triage", "lookup_customer",
            {"email": "nobody@example.com"}, services,
        ))
        assert result["status"] == "error"
        assert result["category"] == "validation"

    def test_classify_billing(self, services):
        result = json.loads(dispatch(
            "triage", "classify_issue",
            {"description": "I was charged for a cancelled order"}, services,
        ))
        assert result["status"] == "success"
        assert result["category"] == "billing"

    def test_account_status_fraud(self, services):
        result = json.loads(dispatch(
            "triage", "check_account_status",
            {"customer_id": "CUST-004"}, services,
        ))
        assert result["status"] == "success"
        assert result["account_active"] is False
        assert result["fraud_flag"] is True


class TestBillingTools:
    def test_get_invoice(self, services):
        result = json.loads(dispatch(
            "billing", "get_invoice",
            {"order_id": "ORD-1001"}, services,
        ))
        assert result["status"] == "success"
        assert result["total"] == 175.97

    def test_refund_without_verification(self, services):
        """CCA Exam Q1: process_refund rejects without customer verification."""
        result = json.loads(dispatch(
            "billing", "process_refund",
            {"order_id": "ORD-1001", "reason": "defective"}, services,
        ))
        assert result["status"] == "error"
        assert result["error_type"] == "prerequisite_violation"
        assert result["category"] == "permission"

    def test_refund_with_verification(self, services):
        result = json.loads(dispatch(
            "billing", "process_refund",
            {"order_id": "ORD-1001", "reason": "defective", "_customer_verified": True},
            services,
        ))
        assert result["status"] == "success"
        assert result["refund_amount"] == 175.97

    def test_refund_fraud_flagged(self, services):
        result = json.loads(dispatch(
            "billing", "process_refund",
            {"order_id": "ORD-1006", "reason": "test", "_customer_verified": True},
            services,
        ))
        assert result["status"] == "error"
        assert result["error_type"] == "fraud_hold"
        assert result["category"] == "permission"

    def test_check_eligibility_within_window(self, services):
        result = json.loads(dispatch(
            "billing", "check_return_eligibility",
            {"order_id": "ORD-1001", "customer_id": "CUST-001"}, services,
        ))
        assert result["status"] == "success"
        assert result["eligible"] is True

    def test_check_eligibility_outside_window(self, services):
        """ORD-1005 is 95 days — outside even gold 90-day override."""
        result = json.loads(dispatch(
            "billing", "check_return_eligibility",
            {"order_id": "ORD-1005", "customer_id": "CUST-005"}, services,
        ))
        assert result["status"] == "success"
        assert result["eligible"] is False
        assert "escalate" in result.get("action", "")


class TestShippingTools:
    def test_track_order(self, services):
        result = json.loads(dispatch(
            "shipping", "track_order",
            {"order_id": "ORD-1001"}, services,
        ))
        assert result["status"] == "success"
        assert result["tracking_available"] is True

    def test_carrier_timeout(self, services):
        result = json.loads(dispatch(
            "shipping", "check_carrier_status",
            {"tracking_number": "DHL-12345", "carrier": "DHL"}, services,
        ))
        assert result["status"] == "error"
        assert result["category"] == "transient"
        assert result["retry_eligible"] is True

    def test_update_address_shipped(self, services):
        result = json.loads(dispatch(
            "shipping", "update_address",
            {"order_id": "ORD-1002", "new_address": "New Address"}, services,
        ))
        assert result["status"] == "error"
        assert result["category"] == "business"


class TestEscalationTools:
    def test_valid_escalation(self, services):
        result = json.loads(dispatch(
            "escalation", "escalate_to_human",
            {"ticket_id": "TKT-5001", "reason": "policy_gap", "summary": "Outside window"},
            services,
        ))
        assert result["status"] == "success"
        assert result["escalation_reason"] == "policy_gap"

    def test_invalid_escalation_reason(self, services):
        """CCA exam: duration and sentiment are NOT valid triggers."""
        result = json.loads(dispatch(
            "escalation", "escalate_to_human",
            {"ticket_id": "TKT-5001", "reason": "call_duration", "summary": "Too long"},
            services,
        ))
        assert result["status"] == "error"
        assert result["error_type"] == "invalid_escalation_reason"

    def test_retention_offer_gold(self, services):
        result = json.loads(dispatch(
            "escalation", "create_retention_offer",
            {"customer_id": "CUST-005", "context": "Unhappy with monitors"},
            services,
        ))
        assert result["status"] == "success"
        assert result["offer"]["type"] == "premium_retention"

    def test_retention_offer_standard_rejected(self, services):
        result = json.loads(dispatch(
            "escalation", "create_retention_offer",
            {"customer_id": "CUST-003", "context": "Wants to leave"},
            services,
        ))
        assert result["status"] == "error"
        assert result["category"] == "business"
