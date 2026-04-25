"""Tool definitions for all 5 support agent types.

CCA Key Concept (D2, Exam Q2): When agents misroute tool calls, the fix
is better tool descriptions — NOT reducing tool count. Every description
here includes negative bounds ("does NOT...") to prevent misrouting.

Contrast with Research: Research has 4 subagent types + coordinator.
Support has 4 subagent types + coordinator, but the coordinator tools
are reactive (per-turn assessment) rather than batch (wave delegation).
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Triage Agent: 4 tools
# ---------------------------------------------------------------------------

TRIAGE_TOOLS: list[dict] = [
    {
        "name": "lookup_customer",
        "description": (
            "Look up a customer by email address or customer ID. "
            "Returns customer record including tier, account status, and history. "
            "This MUST be called before any billing or account operations. "
            "Does NOT modify the customer record. "
            "Does NOT process refunds or check orders (use billing/shipping agents)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "description": "Customer email address"},
                "customer_id": {"type": "string", "description": "Customer ID (if known)"},
            },
        },
    },
    {
        "name": "classify_issue",
        "description": (
            "Classify the customer's issue into a category for routing. "
            "Returns the issue category (billing, shipping, returns, account, general). "
            "Does NOT resolve the issue — only classifies it for routing to "
            "the appropriate specialized agent."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "description": {
                    "type": "string",
                    "description": "Customer's description of their issue",
                },
            },
            "required": ["description"],
        },
    },
    {
        "name": "check_account_status",
        "description": (
            "Check whether a customer's account is active, suspended, or deactivated. "
            "Returns account status and any flags (fraud, payment issues). "
            "Requires a valid customer_id (call lookup_customer first). "
            "Does NOT reactivate accounts (escalation agent handles that)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string", "description": "Customer ID"},
            },
            "required": ["customer_id"],
        },
    },
    {
        "name": "create_ticket",
        "description": (
            "Create a new support ticket for the customer's case. "
            "Returns the ticket ID for tracking throughout the interaction. "
            "Does NOT assign the ticket to a specialized agent (the coordinator "
            "handles routing after ticket creation)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string", "description": "Customer ID"},
                "category": {
                    "type": "string",
                    "enum": ["billing", "shipping", "returns", "account", "general"],
                    "description": "Issue category",
                },
                "subject": {"type": "string", "description": "Brief description of the issue"},
                "priority": {
                    "type": "string",
                    "enum": ["low", "normal", "high", "urgent"],
                    "description": "Ticket priority level",
                },
            },
            "required": ["customer_id", "category", "subject"],
        },
    },
]

# ---------------------------------------------------------------------------
# Billing Agent: 4 tools
# ---------------------------------------------------------------------------

BILLING_TOOLS: list[dict] = [
    {
        "name": "get_invoice",
        "description": (
            "Retrieve invoice details for a specific order. "
            "Returns itemized charges, payment method, and status. "
            "Does NOT process refunds (use process_refund for that). "
            "Does NOT look up orders by customer — requires an order_id."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "process_refund",
        "description": (
            "Process a refund for a specific order. "
            "PREREQUISITE: Customer must be verified (lookup_customer called) "
            "and return eligibility checked (check_return_eligibility called). "
            "This tool will REJECT the call if prerequisites are not met. "
            "Does NOT check eligibility itself — that must be done first."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID to refund"},
                "amount": {
                    "type": "number",
                    "description": "Refund amount (must not exceed order total)",
                },
                "reason": {"type": "string", "description": "Reason for the refund"},
            },
            "required": ["order_id", "reason"],
        },
    },
    {
        "name": "check_return_eligibility",
        "description": (
            "Check whether an order is eligible for return/refund per policy. "
            "Returns eligibility status, applicable policy, and window remaining. "
            "Does NOT process the refund (use process_refund after confirming). "
            "Does NOT override policy — escalation agent handles exceptions."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID to check"},
                "customer_id": {"type": "string", "description": "Customer ID for tier-based policy"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "apply_credit",
        "description": (
            "Apply a store credit to a customer's account as goodwill compensation. "
            "Use when a full refund isn't warranted but customer deserves something. "
            "Does NOT process monetary refunds (use process_refund for that). "
            "Does NOT require return eligibility check."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string", "description": "Customer ID"},
                "amount": {"type": "number", "description": "Credit amount"},
                "reason": {"type": "string", "description": "Reason for the credit"},
            },
            "required": ["customer_id", "amount", "reason"],
        },
    },
]

# ---------------------------------------------------------------------------
# Shipping Agent: 4 tools
# ---------------------------------------------------------------------------

SHIPPING_TOOLS: list[dict] = [
    {
        "name": "track_order",
        "description": (
            "Track the delivery status of an order using its tracking number. "
            "Returns carrier, current status, and estimated delivery date. "
            "May return a transient error if the carrier API is unavailable. "
            "Does NOT modify the order or its shipping details."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID to track"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "update_address",
        "description": (
            "Update the shipping address for an order that has not yet shipped. "
            "Returns success/failure and the updated address. "
            "Does NOT work for orders already shipped or delivered — "
            "those require a carrier redirect (file_delivery_complaint)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID"},
                "new_address": {"type": "string", "description": "New shipping address"},
            },
            "required": ["order_id", "new_address"],
        },
    },
    {
        "name": "file_delivery_complaint",
        "description": (
            "File a complaint for a delivery issue (damaged, lost, wrong item). "
            "Creates a carrier investigation and returns a complaint reference. "
            "Does NOT process refunds (the billing agent handles refunds after "
            "the complaint is filed). Does NOT track packages (use track_order)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID"},
                "complaint_type": {
                    "type": "string",
                    "enum": ["damaged", "lost", "wrong_item", "late", "not_received"],
                    "description": "Type of delivery complaint",
                },
                "details": {"type": "string", "description": "Additional details about the issue"},
            },
            "required": ["order_id", "complaint_type"],
        },
    },
    {
        "name": "check_carrier_status",
        "description": (
            "Check the real-time status with the shipping carrier's API. "
            "Returns detailed tracking events and delivery confirmation. "
            "May time out for some carriers (transient error — retry eligible). "
            "Does NOT modify shipping details or file complaints."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "tracking_number": {"type": "string", "description": "Carrier tracking number"},
                "carrier": {"type": "string", "description": "Carrier name (FedEx, UPS, USPS, DHL)"},
            },
            "required": ["tracking_number", "carrier"],
        },
    },
]

# ---------------------------------------------------------------------------
# Escalation Agent: 4 tools
# ---------------------------------------------------------------------------

ESCALATION_TOOLS: list[dict] = [
    {
        "name": "review_case_history",
        "description": (
            "Review the full history of a support ticket including all agent "
            "interactions and CaseFacts accumulated during the session. "
            "Returns a chronological summary for supervisor review. "
            "Does NOT take action — review only."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string", "description": "Ticket ID to review"},
            },
            "required": ["ticket_id"],
        },
    },
    {
        "name": "apply_exception",
        "description": (
            "Apply a policy exception (e.g., extend return window for VIP). "
            "Requires a valid escalation reason — will REJECT if escalation "
            "is based on call duration or customer sentiment (invalid triggers). "
            "Does NOT process the actual refund (billing agent does that after)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string", "description": "Ticket ID"},
                "exception_type": {
                    "type": "string",
                    "enum": ["extend_return_window", "waive_fee", "upgrade_shipping", "custom"],
                    "description": "Type of exception to apply",
                },
                "justification": {"type": "string", "description": "Business justification"},
            },
            "required": ["ticket_id", "exception_type", "justification"],
        },
    },
    {
        "name": "create_retention_offer",
        "description": (
            "Create a retention offer for a high-value customer at risk of churning. "
            "Considers customer tier, lifetime value, and case history. "
            "Does NOT apply the offer — presents it for the coordinator to "
            "deliver to the customer. Does NOT work for standard-tier customers."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string", "description": "Customer ID"},
                "context": {"type": "string", "description": "Why the customer is at risk"},
            },
            "required": ["customer_id", "context"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": (
            "Escalate the case to a human supervisor when the agent system "
            "cannot resolve it. Valid reasons: low_confidence, retry_exhaustion, "
            "policy_gap, customer_request. "
            "INVALID reasons: call_duration, customer_sentiment — the exam "
            "tests this distinction. Does NOT resolve the case itself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string", "description": "Ticket ID"},
                "reason": {
                    "type": "string",
                    "enum": ["low_confidence", "retry_exhaustion", "policy_gap", "customer_request"],
                    "description": "Escalation reason (must be a valid trigger)",
                },
                "summary": {"type": "string", "description": "Case summary for the supervisor"},
            },
            "required": ["ticket_id", "reason", "summary"],
        },
    },
]

# ---------------------------------------------------------------------------
# Coordinator: 4 tools (REACTIVE, not batch)
# ---------------------------------------------------------------------------

COORDINATOR_TOOLS: list[dict] = [
    {
        "name": "assess_situation",
        "description": (
            "Assess the current state of a support case based on accumulated "
            "CaseFacts. Returns a recommended next action and agent to route to. "
            "Called EACH TURN to decide the next step — unlike Research's upfront "
            "decomposition. Does NOT execute any action itself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "case_facts": {
                    "type": "object",
                    "description": "Current CaseFacts state",
                },
                "customer_message": {
                    "type": "string",
                    "description": "Latest customer message (if any)",
                },
            },
            "required": ["case_facts"],
        },
    },
    {
        "name": "delegate_to_agent",
        "description": (
            "Delegate the current action to a specialized support agent. "
            "The agent receives ONLY the explicit context passed here — it has "
            "no access to the coordinator's conversation history or other agents' "
            "results unless explicitly included. "
            "Does NOT assess what to do (use assess_situation first)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "agent_type": {
                    "type": "string",
                    "enum": ["triage", "billing", "shipping", "escalation"],
                    "description": "Which specialized agent to delegate to",
                },
                "instruction": {"type": "string", "description": "What the agent should do"},
                "context": {
                    "type": "string",
                    "description": "Explicit context (agent sees ONLY this)",
                },
            },
            "required": ["agent_type", "instruction", "context"],
        },
    },
    {
        "name": "update_case_facts",
        "description": (
            "Update the CaseFacts after an agent completes an action. "
            "This is how the coordinator accumulates verified state across "
            "turns. Only updates fields that changed — preserves existing facts. "
            "Does NOT delegate work or assess next steps."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "updates": {
                    "type": "object",
                    "description": "Fields to update in CaseFacts (partial update)",
                },
            },
            "required": ["updates"],
        },
    },
    {
        "name": "resolve_case",
        "description": (
            "Finalize the support case with a resolution. "
            "Generates a SupportResolution including all actions taken and "
            "the final CaseFacts as an audit trail. "
            "Does NOT take further action — this is the terminal step."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "resolution_type": {
                    "type": "string",
                    "enum": ["resolved", "escalated", "pending_customer", "no_action"],
                    "description": "How the case was resolved",
                },
                "summary": {"type": "string", "description": "Resolution summary"},
            },
            "required": ["resolution_type", "summary"],
        },
    },
]

# ---------------------------------------------------------------------------
# Convenience: all tool sets for iteration
# ---------------------------------------------------------------------------

ALL_TOOL_SETS: dict[str, list[dict]] = {
    "triage": TRIAGE_TOOLS,
    "billing": BILLING_TOOLS,
    "shipping": SHIPPING_TOOLS,
    "escalation": ESCALATION_TOOLS,
    "coordinator": COORDINATOR_TOOLS,
}
