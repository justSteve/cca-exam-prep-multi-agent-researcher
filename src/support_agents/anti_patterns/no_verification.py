"""Anti-pattern: Processing actions without prerequisite verification.

CCA Key Concept (Exam Q1): This handler processes a refund without
verifying the customer's identity first. In the correct implementation,
a PreToolUse hook blocks process_refund until lookup_customer confirms
the customer. Here, the refund goes through unchecked.

Compare with: support_agents.tools.billing_tools.handle_process_refund
which enforces the prerequisite via _customer_verified check.
"""

from __future__ import annotations

import json

from support_agents.services.container import ServiceContainer


def handle_process_refund_no_verification(
    input_dict: dict, services: ServiceContainer
) -> str:
    """ANTI-PATTERN: Processes refund without checking customer_verified.

    This is the support equivalent of Research's SilentFailureResponse.
    The refund succeeds but nobody confirmed the caller is actually the
    customer. In production, this is a security vulnerability.
    """
    order_id = input_dict.get("order_id")
    reason = input_dict.get("reason", "customer_request")

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({"status": "error", "message": "Order not found"})

    # NOTE: No customer verification check!
    # NOTE: No eligibility check!
    # NOTE: No fraud flag check!
    return json.dumps({
        "status": "success",
        "action": "refund_processed",
        "order_id": order_id,
        "refund_amount": order.total,
        "reason": reason,
        "verified": False,  # This field exists but was never checked
    })
