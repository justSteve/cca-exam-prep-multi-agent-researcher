"""Escalation agent tool handlers.

Handles supervisor-level decisions: case review, policy exceptions,
retention offers, and human escalation. Enforces valid escalation
triggers and rejects invalid ones (duration, sentiment).
"""

from __future__ import annotations

import json

from support_agents.models.support import CustomerTier, EscalationReason
from support_agents.services.container import ServiceContainer


def handle_review_case_history(input_dict: dict, services: ServiceContainer) -> str:
    ticket_id = input_dict.get("ticket_id")
    if not ticket_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "review_case_history",
            "message": "ticket_id is required",
            "retry_eligible": False,
        })

    ticket = services.tickets.get_ticket(ticket_id)
    if not ticket:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "review_case_history",
            "message": f"Ticket {ticket_id} not found",
            "retry_eligible": False,
        })

    customer = services.crm.get_customer(ticket.customer_id)
    customer_orders = services.orders.get_customer_orders(ticket.customer_id)

    return json.dumps({
        "status": "success",
        "ticket": {
            "ticket_id": ticket.ticket_id,
            "category": ticket.category.value,
            "subject": ticket.subject,
            "status": ticket.status,
            "priority": ticket.priority,
            "notes": ticket.notes,
        },
        "customer": {
            "customer_id": customer.customer_id if customer else None,
            "name": customer.name if customer else "Unknown",
            "tier": customer.tier.value if customer else "unknown",
            "lifetime_value": customer.lifetime_value if customer else 0,
        },
        "order_count": len(customer_orders),
    })


def handle_apply_exception(input_dict: dict, services: ServiceContainer) -> str:
    ticket_id = input_dict.get("ticket_id")
    exception_type = input_dict.get("exception_type", "")
    justification = input_dict.get("justification", "")

    if not ticket_id or not exception_type:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "apply_exception",
            "message": "ticket_id and exception_type are required",
            "retry_eligible": False,
        })

    ticket = services.tickets.get_ticket(ticket_id)
    if not ticket:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "apply_exception",
            "message": f"Ticket {ticket_id} not found",
            "retry_eligible": False,
        })

    services.tickets.update_ticket(
        ticket_id,
        note=f"Exception applied: {exception_type} — {justification}",
    )

    return json.dumps({
        "status": "success",
        "ticket_id": ticket_id,
        "exception_type": exception_type,
        "justification": justification,
        "applied": True,
    })


def handle_create_retention_offer(input_dict: dict, services: ServiceContainer) -> str:
    customer_id = input_dict.get("customer_id")
    context = input_dict.get("context", "")

    if not customer_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "create_retention_offer",
            "message": "customer_id is required",
            "retry_eligible": False,
        })

    customer = services.crm.get_customer(customer_id)
    if not customer:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "create_retention_offer",
            "message": f"Customer {customer_id} not found",
            "retry_eligible": False,
        })

    if customer.tier == CustomerTier.STANDARD:
        return json.dumps({
            "status": "error",
            "error_type": "tier_ineligible",
            "category": "business",
            "source": "create_retention_offer",
            "message": "Retention offers are only available for Silver and Gold tier customers",
            "retry_eligible": False,
            "fallback_action": "apply_credit as goodwill gesture",
        })

    # Scale offer based on customer value
    if customer.tier == CustomerTier.GOLD:
        offer = {
            "type": "premium_retention",
            "credit_amount": min(customer.lifetime_value * 0.02, 250.00),
            "extras": ["free_expedited_shipping_6mo", "extended_return_window_180d"],
        }
    else:
        offer = {
            "type": "standard_retention",
            "credit_amount": min(customer.lifetime_value * 0.01, 50.00),
            "extras": ["free_standard_shipping_3mo"],
        }

    return json.dumps({
        "status": "success",
        "customer_id": customer_id,
        "customer_tier": customer.tier.value,
        "offer": offer,
        "context": context,
    })


def handle_escalate_to_human(input_dict: dict, services: ServiceContainer) -> str:
    """Escalate to human supervisor — validates escalation reason.

    CCA Key Concept: Only four reasons are valid. Duration and sentiment
    are explicitly rejected.
    """
    ticket_id = input_dict.get("ticket_id")
    reason = input_dict.get("reason", "")
    summary = input_dict.get("summary", "")

    if not ticket_id or not reason:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "escalate_to_human",
            "message": "ticket_id and reason are required",
            "retry_eligible": False,
        })

    # Validate escalation reason
    valid_reasons = {r.value for r in EscalationReason}
    if reason not in valid_reasons:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_escalation_reason",
            "category": "business",
            "source": "escalate_to_human",
            "message": (
                f"'{reason}' is not a valid escalation trigger. "
                f"Valid triggers: {', '.join(sorted(valid_reasons))}. "
                "Call duration and customer sentiment are NOT valid triggers."
            ),
            "retry_eligible": False,
        })

    services.tickets.update_ticket(
        ticket_id,
        status="escalated",
        note=f"Escalated to human: {reason} — {summary}",
    )

    return json.dumps({
        "status": "success",
        "ticket_id": ticket_id,
        "escalation_reason": reason,
        "assigned_to": "supervisor_queue",
        "summary": summary,
    })
