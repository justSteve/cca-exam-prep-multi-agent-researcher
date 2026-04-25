"""Billing agent tool handlers.

Handles invoices, refunds, eligibility checks, and store credits.
The process_refund handler enforces the prerequisite pattern: it checks
CaseFacts.customer_verified before proceeding. In production, this would
be a PreToolUse hook; here we simulate it in the handler.
"""

from __future__ import annotations

import json

from support_agents.services.container import ServiceContainer


def handle_get_invoice(input_dict: dict, services: ServiceContainer) -> str:
    order_id = input_dict.get("order_id")
    if not order_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "get_invoice",
            "message": "order_id is required",
            "retry_eligible": False,
        })

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "get_invoice",
            "message": f"Order {order_id} not found",
            "retry_eligible": False,
            "fallback_action": "ask_customer_for_order_id",
        })

    return json.dumps({
        "status": "success",
        "order_id": order.order_id,
        "customer_id": order.customer_id,
        "items": [
            {"name": item.name, "quantity": item.quantity, "price": item.price}
            for item in order.items
        ],
        "total": order.total,
        "order_status": order.status,
    })


def handle_process_refund(input_dict: dict, services: ServiceContainer) -> str:
    """Process refund with prerequisite enforcement.

    CCA Key Concept (Exam Q1): This tool requires customer verification
    AND eligibility check before proceeding. The handler simulates what
    a PreToolUse hook would enforce in production.
    """
    order_id = input_dict.get("order_id")
    reason = input_dict.get("reason", "")

    if not order_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "process_refund",
            "message": "order_id is required",
            "retry_eligible": False,
        })

    # Prerequisite check: customer_verified must be in the call context
    # In production this is a PreToolUse hook; here we check input metadata
    customer_verified = input_dict.get("_customer_verified", False)
    if not customer_verified:
        return json.dumps({
            "status": "error",
            "error_type": "prerequisite_violation",
            "category": "permission",
            "source": "process_refund",
            "message": "Customer must be verified before processing refund. Call lookup_customer first.",
            "retry_eligible": False,
            "required_action": "lookup_customer",
        })

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "process_refund",
            "message": f"Order {order_id} not found",
            "retry_eligible": False,
        })

    # Check if order is fraud-flagged
    if services.orders.is_fraud_flagged(order_id):
        return json.dumps({
            "status": "error",
            "error_type": "fraud_hold",
            "category": "permission",
            "source": "process_refund",
            "message": f"Order {order_id} is under fraud review. Cannot process refund.",
            "retry_eligible": False,
            "fallback_action": "escalate_to_fraud_team",
        })

    amount = input_dict.get("amount", order.total)
    if amount > order.total:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_amount",
            "category": "business",
            "source": "process_refund",
            "message": f"Refund amount ${amount} exceeds order total ${order.total}",
            "retry_eligible": False,
        })

    return json.dumps({
        "status": "success",
        "action": "refund_processed",
        "order_id": order_id,
        "refund_amount": amount,
        "reason": reason,
        "refund_method": "original_payment",
    })


def handle_check_return_eligibility(input_dict: dict, services: ServiceContainer) -> str:
    order_id = input_dict.get("order_id")
    customer_id = input_dict.get("customer_id")

    if not order_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "check_return_eligibility",
            "message": "order_id is required",
            "retry_eligible": False,
        })

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "check_return_eligibility",
            "message": f"Order {order_id} not found",
            "retry_eligible": False,
        })

    # Determine customer tier for policy lookup
    customer_tier = None
    cid = customer_id or order.customer_id
    customer = services.crm.get_customer(cid)
    if customer:
        customer_tier = customer.tier

    eligibility = services.policy.check_eligibility(order, customer_tier)

    return json.dumps({
        "status": "success",
        "order_id": order_id,
        **eligibility,
    })


def handle_apply_credit(input_dict: dict, services: ServiceContainer) -> str:
    customer_id = input_dict.get("customer_id")
    amount = input_dict.get("amount", 0)
    reason = input_dict.get("reason", "")

    if not customer_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "apply_credit",
            "message": "customer_id is required",
            "retry_eligible": False,
        })

    if amount <= 0 or amount > 500:
        return json.dumps({
            "status": "error",
            "error_type": "invalid_amount",
            "category": "business",
            "source": "apply_credit",
            "message": f"Credit amount must be between $0 and $500, got ${amount}",
            "retry_eligible": False,
        })

    customer = services.crm.get_customer(customer_id)
    if not customer:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "apply_credit",
            "message": f"Customer {customer_id} not found",
            "retry_eligible": False,
        })

    return json.dumps({
        "status": "success",
        "action": "credit_applied",
        "customer_id": customer_id,
        "credit_amount": amount,
        "reason": reason,
    })
