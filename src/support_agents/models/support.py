"""Pydantic models for the customer support resolution system.

Covers the full lifecycle: customer lookup, case classification, per-turn
CaseFacts accumulation, escalation tracking, and final resolution.

Key contrast with Research models: Research has SubTask with depends_on for
batch decomposition. Support has CaseFacts for reactive state accumulation.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class CustomerTier(StrEnum):
    """Customer value tier affecting SLA and policy flexibility."""

    GOLD = "gold"
    SILVER = "silver"
    STANDARD = "standard"


class IssueCategory(StrEnum):
    """Top-level issue classification for routing."""

    BILLING = "billing"
    SHIPPING = "shipping"
    RETURNS = "returns"
    ACCOUNT = "account"
    GENERAL = "general"


class EscalationReason(StrEnum):
    """Valid escalation triggers per CCA exam patterns.

    CCA Key Concept: Valid triggers are low_confidence, retry_exhaustion,
    policy_gap, and customer_request. Duration and sentiment are NOT valid
    triggers — the exam tests this distinction explicitly.
    """

    LOW_CONFIDENCE = "low_confidence"
    RETRY_EXHAUSTION = "retry_exhaustion"
    POLICY_GAP = "policy_gap"
    CUSTOMER_REQUEST = "customer_request"


class CaseFacts(BaseModel):
    """Persistent context extracted across turns.

    CCA Key Concept (D5): Instead of dumping raw CRM data into agent context,
    the coordinator maintains a structured CaseFacts block. Only verified
    booleans and relevant IDs enter the coordinator's reasoning — the dynamic
    filtering principle from Tool Calling 2.0.

    This is the reactive equivalent of Research's SubTask.context: explicitly
    selected information, not inherited conversation history.
    """

    customer_verified: bool = False
    customer_id: str | None = None
    customer_tier: CustomerTier | None = None
    order_found: bool = False
    order_id: str | None = None
    order_status: str | None = None
    issue_category: IssueCategory | None = None
    policy_checked: bool = False
    policy_eligible: bool = False
    refund_processed: bool = False
    escalated: bool = False
    escalation_reason: EscalationReason | None = None
    turn_count: int = 0
    agent_actions: list[str] = Field(default_factory=list)


class CustomerRecord(BaseModel):
    """A customer in the CRM system."""

    customer_id: str
    name: str
    email: str
    tier: CustomerTier
    account_active: bool = True
    lifetime_value: float = 0.0
    open_tickets: int = 0


class OrderRecord(BaseModel):
    """An order in the order management system."""

    order_id: str
    customer_id: str
    items: list[OrderItem] = Field(default_factory=list)
    total: float
    status: str  # "pending", "processing", "shipped", "delivered", "cancelled", "returned"
    delivery_date: str | None = None
    shipping_address: str = ""
    carrier: str = ""
    tracking_number: str = ""


class OrderItem(BaseModel):
    """A line item within an order."""

    item_id: str
    name: str
    quantity: int
    price: float


class ReturnPolicy(BaseModel):
    """A return/refund policy rule."""

    policy_id: str
    category: str
    window_days: int
    conditions: list[str] = Field(default_factory=list)
    exceptions: list[str] = Field(default_factory=list)
    refund_type: str = "original_payment"  # "original_payment", "store_credit", "exchange"


class SupportTicket(BaseModel):
    """A support ticket in the ticketing system."""

    ticket_id: str
    customer_id: str
    category: IssueCategory
    subject: str
    status: str = "open"  # "open", "in_progress", "waiting_customer", "resolved", "closed"
    priority: str = "normal"  # "low", "normal", "high", "urgent"
    assigned_agent: str | None = None
    notes: list[str] = Field(default_factory=list)


class EscalationRecord(BaseModel):
    """A documented escalation with reason and outcome.

    CCA Key Concept: The reason field uses EscalationReason enum — only
    the four valid triggers. If you find yourself wanting to add
    'call_duration' or 'customer_angry', that's the anti-pattern.
    """

    ticket_id: str
    reason: EscalationReason
    context: str
    outcome: str = ""
    supervisor_override: bool = False


class SupportResolution(BaseModel):
    """Final output of the support coordinator.

    Parallel to Research's ResearchReport. Includes the accumulated CaseFacts
    as an audit trail of what was verified and what actions were taken.
    """

    ticket_id: str
    customer_id: str
    category: IssueCategory
    resolution_type: str  # "resolved", "escalated", "pending_customer", "no_action"
    actions_taken: list[str] = Field(default_factory=list)
    case_facts: CaseFacts = Field(default_factory=CaseFacts)
    escalation: EscalationRecord | None = None
    satisfaction_risk: str = "low"  # "low", "medium", "high"


# Forward reference resolution
OrderRecord.model_rebuild()
