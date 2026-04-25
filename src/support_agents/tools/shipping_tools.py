"""Shipping agent tool handlers.

Includes simulated carrier API with transient error behavior (timeout)
to demonstrate the retry-eligible error pattern.
"""

from __future__ import annotations

import json

from support_agents.services.container import ServiceContainer


def handle_track_order(input_dict: dict, services: ServiceContainer) -> str:
    order_id = input_dict.get("order_id")
    if not order_id:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "track_order",
            "message": "order_id is required",
            "retry_eligible": False,
        })

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "track_order",
            "message": f"Order {order_id} not found",
            "retry_eligible": False,
        })

    if not order.tracking_number:
        return json.dumps({
            "status": "success",
            "order_id": order_id,
            "tracking_available": False,
            "order_status": order.status,
            "message": "No tracking number assigned yet",
        })

    tracking = services.orders.track_shipment(order.tracking_number)
    if not tracking:
        return json.dumps({
            "status": "success",
            "order_id": order_id,
            "tracking_available": True,
            "tracking_number": order.tracking_number,
            "carrier": order.carrier,
            "carrier_status": "unknown",
            "message": "Tracking number exists but carrier status unavailable",
        })

    return json.dumps({
        "status": "success",
        "order_id": order_id,
        "tracking_available": True,
        "tracking_number": order.tracking_number,
        "carrier": tracking.get("carrier", order.carrier),
        "carrier_status": tracking.get("status", "unknown"),
        "delivery_date": tracking.get("delivery_date"),
        "eta": tracking.get("eta"),
    })


def handle_update_address(input_dict: dict, services: ServiceContainer) -> str:
    order_id = input_dict.get("order_id")
    new_address = input_dict.get("new_address", "")

    if not order_id or not new_address:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "update_address",
            "message": "order_id and new_address are required",
            "retry_eligible": False,
        })

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "update_address",
            "message": f"Order {order_id} not found",
            "retry_eligible": False,
        })

    if order.status in ("shipped", "delivered"):
        return json.dumps({
            "status": "error",
            "error_type": "order_already_shipped",
            "category": "business",
            "source": "update_address",
            "message": f"Order {order_id} is {order.status} — address cannot be changed. File a delivery complaint instead.",
            "retry_eligible": False,
            "fallback_action": "file_delivery_complaint",
        })

    return json.dumps({
        "status": "success",
        "order_id": order_id,
        "old_address": order.shipping_address,
        "new_address": new_address,
    })


def handle_file_delivery_complaint(input_dict: dict, services: ServiceContainer) -> str:
    order_id = input_dict.get("order_id")
    complaint_type = input_dict.get("complaint_type", "")
    details = input_dict.get("details", "")

    if not order_id or not complaint_type:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "file_delivery_complaint",
            "message": "order_id and complaint_type are required",
            "retry_eligible": False,
        })

    order = services.orders.get_order(order_id)
    if not order:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "file_delivery_complaint",
            "message": f"Order {order_id} not found",
            "retry_eligible": False,
        })

    complaint_ref = f"CMP-{order_id[-4:]}-{complaint_type[:3].upper()}"

    return json.dumps({
        "status": "success",
        "complaint_reference": complaint_ref,
        "order_id": order_id,
        "complaint_type": complaint_type,
        "carrier": order.carrier,
        "investigation_eta": "3-5 business days",
    })


def handle_check_carrier_status(input_dict: dict, services: ServiceContainer) -> str:
    """Check carrier API — may return transient timeout error."""
    tracking_number = input_dict.get("tracking_number", "")
    carrier = input_dict.get("carrier", "")

    if not tracking_number:
        return json.dumps({
            "status": "error",
            "error_type": "missing_parameter",
            "category": "validation",
            "source": "check_carrier_status",
            "message": "tracking_number is required",
            "retry_eligible": False,
        })

    # Simulate carrier API timeout (transient error)
    if services.orders.carrier_times_out(carrier):
        return json.dumps({
            "status": "error",
            "error_type": "timeout",
            "category": "transient",
            "source": f"carrier_api_{carrier}",
            "message": f"{carrier} API timed out after 30 seconds",
            "retry_eligible": True,
            "fallback_action": "use_track_order_for_cached_status",
        })

    tracking = services.orders.track_shipment(tracking_number)
    if not tracking:
        return json.dumps({
            "status": "error",
            "error_type": "not_found",
            "category": "validation",
            "source": "check_carrier_status",
            "message": f"Tracking number {tracking_number} not found with {carrier}",
            "retry_eligible": False,
        })

    return json.dumps({
        "status": "success",
        "tracking_number": tracking_number,
        **tracking,
    })
