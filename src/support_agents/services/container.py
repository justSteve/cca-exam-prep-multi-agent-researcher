"""Service container bundling all simulated support services.

Follows the same frozen-dataclass pattern as the Research scenario.
Services are injected into tool handlers, never imported directly.
"""

from __future__ import annotations

from dataclasses import dataclass

from support_agents.services.crm import CRMService
from support_agents.services.order_system import OrderService
from support_agents.services.policy_engine import PolicyEngine
from support_agents.services.ticket_system import TicketService


@dataclass(frozen=True)
class ServiceContainer:
    """Immutable container holding all simulated support services."""

    crm: CRMService
    orders: OrderService
    policy: PolicyEngine
    tickets: TicketService
