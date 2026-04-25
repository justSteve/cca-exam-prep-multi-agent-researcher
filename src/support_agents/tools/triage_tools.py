"""Triage agent tool handlers.

Handles customer lookup, issue classification, account status checks,
and ticket creation. The triage agent is always the first agent in the
support flow — it establishes CaseFacts that downstream agents depend on.
"""

from __future__ import annotations

import json

from support_agents.services.container import ServiceContainer


def handle_lookup_customer(input_dict: dict, services: ServiceContainer) -> str:
    email = input_dict.get("email")
    customer_id = input_dict.get("customer_id")

    if not email and not customer_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "lookup_customer",
            "message": "Either email or customer_id is required",
            "retry_eligible": False,
            "fallback_action": None,
        })

    customer = None
    if customer_id:
        customer = services.crm.get_customer(customer_id)
    elif email:
        customer = services.crm.lookup_by_email(email)

    if not customer:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "lookup_customer",
            "message": f"No customer found for {'ID ' + customer_id if customer_id else 'email ' + email}",
            "retry_eligible": False,
            "fallback_action": "ask_customer_for_correct_info",
        })

    return json.dumps({
        "status": "success",
        "customer": {
            "customer_id": customer.customer_id,
            "name": customer.name,
            "email": customer.email,
            "tier": customer.tier.value,
            "account_active": customer.account_active,
            "lifetime_value": customer.lifetime_value,
            "open_tickets": customer.open_tickets,
        },
    })


def handle_classify_issue(input_dict: dict, services: ServiceContainer) -> str:
    description = input_dict.get("description", "").lower()

    keywords = {
        "billing": ["charge", "refund", "invoice", "payment", "bill", "credit", "charged"],
        "shipping": ["track", "delivery", "shipped", "carrier", "address", "package", "lost"],
        "returns": ["return", "exchange", "defective", "broken", "not working", "damaged"],
        "account": ["password", "login", "account", "deactivat", "suspend"],
    }

    scores: dict[str, int] = {}
    for category, words in keywords.items():
        scores[category] = sum(1 for w in words if w in description)

    if not any(scores.values()):
        category = "general"
        confidence = 0.3
    else:
        category = max(scores, key=lambda k: scores[k])
        total_matches = sum(scores.values())
        confidence = min(scores[category] / max(total_matches, 1), 1.0)

    return json.dumps({
        "status": "success",
        "category": category,
        "confidence": round(confidence, 2),
        "all_scores": scores,
    })


def handle_check_account_status(input_dict: dict, services: ServiceContainer) -> str:
    customer_id = input_dict.get("customer_id")
    if not customer_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "check_account_status",
            "message": "customer_id is required",
            "retry_eligible": False,
        })

    customer = services.crm.get_customer(customer_id)
    if not customer:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "check_account_status",
            "message": f"Customer {customer_id} not found",
            "retry_eligible": False,
        })

    # Check for fraud flags on any orders
    customer_orders = services.orders.get_customer_orders(customer_id)
    has_fraud_flag = any(services.orders.is_fraud_flagged(o.order_id) for o in customer_orders)

    return json.dumps({
        "status": "success",
        "customer_id": customer_id,
        "account_active": customer.account_active,
        "fraud_flag": has_fraud_flag,
        "open_tickets": customer.open_tickets,
        "tier": customer.tier.value,
    })


def handle_create_ticket(input_dict: dict, services: ServiceContainer) -> str:
    customer_id = input_dict.get("customer_id")
    category = input_dict.get("category", "general")
    subject = input_dict.get("subject", "")
    priority = input_dict.get("priority", "normal")

    if not customer_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "create_ticket",
            "message": "customer_id is required",
            "retry_eligible": False,
        })

    from support_agents.models.support import IssueCategory
    try:
        cat = IssueCategory(category)
    except ValueError:
        cat = IssueCategory.GENERAL

    ticket = services.tickets.create_ticket(
        customer_id=customer_id,
        category=cat,
        subject=subject,
        priority=priority,
    )

    return json.dumps({
        "status": "success",
        "ticket_id": ticket.ticket_id,
        "category": ticket.category.value,
        "priority": ticket.priority,
    })
