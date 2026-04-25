"""Tests for support scenario services."""

import pytest

from support_agents.models.support import CustomerTier
from support_agents.services.container import ServiceContainer
from support_agents.services.crm import CRMService
from support_agents.services.order_system import OrderService
from support_agents.services.policy_engine import PolicyEngine
from support_agents.services.ticket_system import TicketService


@pytest.fixture
def services():
    return ServiceContainer(
        crm=CRMService(),
        orders=OrderService(),
        policy=PolicyEngine(),
        tickets=TicketService(),
    )


class TestCRM:
    def test_get_customer_by_id(self, services):
        c = services.crm.get_customer("CUST-001")
        assert c is not None
        assert c.name == "Alice Chen"
        assert c.tier == CustomerTier.GOLD

    def test_lookup_by_email(self, services):
        c = services.crm.lookup_by_email("bob.martinez@example.com")
        assert c is not None
        assert c.customer_id == "CUST-002"

    def test_missing_customer(self, services):
        assert services.crm.get_customer("CUST-999") is None
        assert services.crm.lookup_by_email("nobody@example.com") is None

    def test_deactivated_account(self, services):
        assert not services.crm.is_account_active("CUST-004")
        assert services.crm.is_account_active("CUST-001")


class TestOrders:
    def test_get_order(self, services):
        order = services.orders.get_order("ORD-1001")
        assert order is not None
        assert order.customer_id == "CUST-001"
        assert len(order.items) == 2

    def test_customer_orders(self, services):
        orders = services.orders.get_customer_orders("CUST-001")
        assert len(orders) == 2

    def test_fraud_flag(self, services):
        assert services.orders.is_fraud_flagged("ORD-1006")
        assert not services.orders.is_fraud_flagged("ORD-1001")

    def test_track_shipment(self, services):
        status = services.orders.track_shipment("FX-789456123")
        assert status is not None
        assert status["status"] == "delivered"

    def test_carrier_timeout(self, services):
        assert services.orders.carrier_times_out("DHL")
        assert not services.orders.carrier_times_out("FedEx")


class TestPolicy:
    def test_within_window(self, services):
        order = services.orders.get_order("ORD-1001")
        result = services.policy.check_eligibility(order)
        assert result["eligible"] is True

    def test_outside_window(self, services):
        order = services.orders.get_order("ORD-1005")
        result = services.policy.check_eligibility(order)
        assert result["eligible"] is False
        assert "outside_return_window" in result["reason"]

    def test_gold_override_within_window(self, services):
        """ORD-1001 is 15 days old — within gold 90-day window."""
        order = services.orders.get_order("ORD-1001")
        result = services.policy.check_eligibility(order, CustomerTier.GOLD)
        assert result["eligible"] is True

    def test_gold_override_outside_window(self, services):
        """ORD-1005 is 95 days old — outside even gold window. Needs escalation."""
        order = services.orders.get_order("ORD-1005")
        result = services.policy.check_eligibility(order, CustomerTier.GOLD)
        assert result["eligible"] is False
        assert "escalate" in result["action"]

    def test_cancelled_order(self, services):
        order = services.orders.get_order("ORD-1004")
        result = services.policy.check_eligibility(order)
        assert result["eligible"] is True
        assert result["reason"] == "order_already_cancelled"


class TestTickets:
    def test_get_existing_ticket(self, services):
        ticket = services.tickets.get_ticket("TKT-5001")
        assert ticket is not None
        assert ticket.customer_id == "CUST-001"

    def test_create_ticket(self, services):
        from support_agents.models.support import IssueCategory
        ticket = services.tickets.create_ticket(
            customer_id="CUST-002",
            category=IssueCategory.BILLING,
            subject="Test ticket",
        )
        assert ticket.ticket_id.startswith("TKT-")
        assert ticket.status == "open"

    def test_update_ticket(self, services):
        services.tickets.update_ticket("TKT-5001", status="in_progress", note="Working on it")
        ticket = services.tickets.get_ticket("TKT-5001")
        assert ticket.status == "in_progress"
        assert "Working on it" in ticket.notes
