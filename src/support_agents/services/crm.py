"""CRM service — customer lookup and account management.

All data is in-memory from the data layer. No external calls.
"""

from __future__ import annotations

from support_agents.data.customers import CUSTOMER_BY_EMAIL, CUSTOMERS
from support_agents.models.support import CustomerRecord


class CRMService:
    """Simulated CRM with deterministic data."""

    def __init__(
        self,
        customers: dict[str, CustomerRecord] | None = None,
        email_index: dict[str, str] | None = None,
    ) -> None:
        self._customers = customers or CUSTOMERS
        self._email_index = email_index or CUSTOMER_BY_EMAIL

    def get_customer(self, customer_id: str) -> CustomerRecord | None:
        return self._customers.get(customer_id)

    def lookup_by_email(self, email: str) -> CustomerRecord | None:
        cid = self._email_index.get(email)
        if cid:
            return self._customers.get(cid)
        return None

    def is_account_active(self, customer_id: str) -> bool:
        customer = self._customers.get(customer_id)
        return customer.account_active if customer else False
