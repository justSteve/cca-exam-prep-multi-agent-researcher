"""Order management service — order lookup, status, carrier tracking.

Includes simulated carrier API with timeout behavior for transient error demos.
"""

from __future__ import annotations

from support_agents.data.customers import (
    CARRIER_STATUS,
    FRAUD_FLAGGED_ORDERS,
    ORDERS,
    ORDERS_BY_CUSTOMER,
    TIMEOUT_CARRIERS,
)
from support_agents.models.support import OrderRecord


class OrderService:
    """Simulated order management system."""

    def __init__(
        self,
        orders: dict[str, OrderRecord] | None = None,
        orders_by_customer: dict[str, list[str]] | None = None,
        carrier_status: dict[str, dict] | None = None,
        fraud_flagged: set[str] | None = None,
        timeout_carriers: set[str] | None = None,
    ) -> None:
        self._orders = orders or ORDERS
        self._by_customer = orders_by_customer or ORDERS_BY_CUSTOMER
        self._carrier_status = carrier_status or CARRIER_STATUS
        self._fraud_flagged = fraud_flagged or FRAUD_FLAGGED_ORDERS
        self._timeout_carriers = timeout_carriers or TIMEOUT_CARRIERS

    def get_order(self, order_id: str) -> OrderRecord | None:
        return self._orders.get(order_id)

    def get_customer_orders(self, customer_id: str) -> list[OrderRecord]:
        order_ids = self._by_customer.get(customer_id, [])
        return [self._orders[oid] for oid in order_ids if oid in self._orders]

    def track_shipment(self, tracking_number: str) -> dict | None:
        return self._carrier_status.get(tracking_number)

    def is_fraud_flagged(self, order_id: str) -> bool:
        return order_id in self._fraud_flagged

    def carrier_times_out(self, carrier: str) -> bool:
        return carrier in self._timeout_carriers
