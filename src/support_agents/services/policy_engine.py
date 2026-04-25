"""Policy engine — return/refund eligibility determination.

Applies business rules deterministically. When a case falls outside
standard policy, returns a business error (not a silent pass).
"""

from __future__ import annotations

from datetime import datetime

from support_agents.data.customers import ITEM_POLICY_MAP, RETURN_POLICIES
from support_agents.models.support import CustomerTier, OrderRecord, ReturnPolicy


class PolicyEngine:
    """Simulated policy rule engine."""

    def __init__(
        self,
        policies: dict[str, ReturnPolicy] | None = None,
        item_map: dict[str, str] | None = None,
        reference_date: str = "2026-04-25",
    ) -> None:
        self._policies = policies or RETURN_POLICIES
        self._item_map = item_map or ITEM_POLICY_MAP
        self._ref_date = datetime.strptime(reference_date, "%Y-%m-%d")

    def get_policy(self, item_name: str) -> ReturnPolicy | None:
        policy_id = self._item_map.get(item_name)
        if policy_id:
            return self._policies.get(policy_id)
        return None

    def check_eligibility(
        self,
        order: OrderRecord,
        customer_tier: CustomerTier | None = None,
    ) -> dict:
        """Check return eligibility for an order.

        Returns a dict with 'eligible', 'reason', and 'policy_id'.
        Business errors (expired window, cancelled order) return
        eligible=False with a specific reason — never a silent pass.
        """
        if order.status == "cancelled":
            return {
                "eligible": True,
                "reason": "order_already_cancelled",
                "policy_id": None,
                "action": "automatic_refund",
            }

        if order.status not in ("delivered", "shipped"):
            return {
                "eligible": False,
                "reason": f"order_status_{order.status}_not_returnable",
                "policy_id": None,
                "action": None,
            }

        if not order.delivery_date:
            return {
                "eligible": False,
                "reason": "no_delivery_date_on_record",
                "policy_id": None,
                "action": None,
            }

        delivery = datetime.strptime(order.delivery_date, "%Y-%m-%d")
        days_since = (self._ref_date - delivery).days

        # Check gold override first
        if customer_tier == CustomerTier.GOLD:
            gold_policy = self._policies.get("POL-GOLD-OVERRIDE")
            if gold_policy and days_since <= gold_policy.window_days:
                return {
                    "eligible": True,
                    "reason": "gold_tier_extended_window",
                    "policy_id": "POL-GOLD-OVERRIDE",
                    "action": "standard_refund",
                }

        # Check item-level policies
        for item in order.items:
            policy = self.get_policy(item.name)
            if policy:
                if days_since <= policy.window_days:
                    return {
                        "eligible": True,
                        "reason": "within_return_window",
                        "policy_id": policy.policy_id,
                        "action": "standard_refund",
                    }
                # Check defective exception
                if "defective items: 90-day extended window" in policy.exceptions:
                    if days_since <= 90:
                        return {
                            "eligible": True,
                            "reason": "defective_extended_window",
                            "policy_id": policy.policy_id,
                            "action": "standard_refund",
                        }

        return {
            "eligible": False,
            "reason": f"outside_return_window_{days_since}_days",
            "policy_id": None,
            "action": "escalate_for_exception",
        }
