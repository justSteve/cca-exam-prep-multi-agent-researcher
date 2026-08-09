"""Pre-built simulated data for support services.

Includes edge cases the CCA exam targets: VIP customer needing retention,
expired return window needing policy exception, fraudulent order needing
escalation, multi-issue case needing triage across agents.

All data is deterministic for reproducible demos and testing.
"""

from __future__ import annotations

from support_agents.models.support import (
    CustomerRecord,
    CustomerTier,
    IssueCategory,
    OrderItem,
    OrderRecord,
    ReturnPolicy,
    SupportTicket,
)

# ---------------------------------------------------------------------------
# CRM: Customer records
# ---------------------------------------------------------------------------

CUSTOMERS: dict[str, CustomerRecord] = {
    "CUST-001": CustomerRecord(
        customer_id="CUST-001",
        name="Alice Chen",
        email="alice.chen@example.com",
        tier=CustomerTier.GOLD,
        account_active=True,
        lifetime_value=12500.00,
        open_tickets=1,
    ),
    "CUST-002": CustomerRecord(
        customer_id="CUST-002",
        name="Bob Martinez",
        email="bob.martinez@example.com",
        tier=CustomerTier.SILVER,
        account_active=True,
        lifetime_value=3200.00,
        open_tickets=0,
    ),
    "CUST-003": CustomerRecord(
        customer_id="CUST-003",
        name="Carol Davis",
        email="carol.davis@example.com",
        tier=CustomerTier.STANDARD,
        account_active=True,
        lifetime_value=450.00,
        open_tickets=2,
    ),
    "CUST-004": CustomerRecord(
        customer_id="CUST-004",
        name="Dan Wilson",
        email="dan.wilson@example.com",
        tier=CustomerTier.STANDARD,
        account_active=False,  # Deactivated account — edge case
        lifetime_value=100.00,
        open_tickets=0,
    ),
    "CUST-005": CustomerRecord(
        customer_id="CUST-005",
        name="Eve Thompson",
        email="eve.thompson@example.com",
        tier=CustomerTier.GOLD,
        account_active=True,
        lifetime_value=28000.00,
        open_tickets=1,
    ),
}

# Lookup by email (common support flow: customer provides email, not ID)
CUSTOMER_BY_EMAIL: dict[str, str] = {
    c.email: c.customer_id for c in CUSTOMERS.values()
}

# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

ORDERS: dict[str, OrderRecord] = {
    "ORD-1001": OrderRecord(
        order_id="ORD-1001",
        customer_id="CUST-001",
        items=[
            OrderItem(item_id="ITEM-A1", name="Wireless Headphones", quantity=1, price=149.99),
            OrderItem(item_id="ITEM-A2", name="USB-C Cable", quantity=2, price=12.99),
        ],
        total=175.97,
        status="delivered",
        delivery_date="2026-04-10",
        shipping_address="123 Main St, Portland, OR 97201",
        carrier="FedEx",
        tracking_number="FX-789456123",
    ),
    "ORD-1002": OrderRecord(
        order_id="ORD-1002",
        customer_id="CUST-001",
        items=[
            OrderItem(item_id="ITEM-B1", name="Bluetooth Speaker", quantity=1, price=89.99),
        ],
        total=89.99,
        status="shipped",
        delivery_date=None,
        shipping_address="123 Main St, Portland, OR 97201",
        carrier="UPS",
        tracking_number="1Z-999AA1-0123456784",
    ),
    "ORD-1003": OrderRecord(
        order_id="ORD-1003",
        customer_id="CUST-002",
        items=[
            OrderItem(item_id="ITEM-C1", name="Laptop Stand", quantity=1, price=59.99),
            OrderItem(item_id="ITEM-C2", name="Keyboard", quantity=1, price=129.99),
        ],
        total=189.98,
        status="delivered",
        delivery_date="2026-03-15",
        shipping_address="456 Oak Ave, Seattle, WA 98101",
        carrier="USPS",
        tracking_number="9400111899223100001234",
    ),
    "ORD-1004": OrderRecord(
        order_id="ORD-1004",
        customer_id="CUST-003",
        items=[
            OrderItem(item_id="ITEM-D1", name="Phone Case", quantity=3, price=24.99),
        ],
        total=74.97,
        status="cancelled",
        delivery_date=None,
        shipping_address="789 Elm Dr, Austin, TX 78701",
        carrier="",
        tracking_number="",
    ),
    "ORD-1005": OrderRecord(
        order_id="ORD-1005",
        customer_id="CUST-005",
        items=[
            OrderItem(item_id="ITEM-E1", name="4K Monitor", quantity=2, price=599.99),
            OrderItem(item_id="ITEM-E2", name="Monitor Arm", quantity=2, price=89.99),
        ],
        total=1379.96,
        status="delivered",
        delivery_date="2026-01-20",  # Delivered 3+ months ago — outside return window
        shipping_address="321 Pine Rd, San Francisco, CA 94102",
        carrier="FedEx",
        tracking_number="FX-456789012",
    ),
    # Suspicious order — flagged for fraud review
    "ORD-1006": OrderRecord(
        order_id="ORD-1006",
        customer_id="CUST-004",
        items=[
            OrderItem(item_id="ITEM-F1", name="Gaming Console", quantity=5, price=499.99),
        ],
        total=2499.95,
        status="processing",
        delivery_date=None,
        shipping_address="999 Unknown Blvd, Nowhere, XX 00000",
        carrier="",
        tracking_number="",
    ),
}

# Orders by customer
ORDERS_BY_CUSTOMER: dict[str, list[str]] = {}
for _oid, _order in ORDERS.items():
    ORDERS_BY_CUSTOMER.setdefault(_order.customer_id, []).append(_oid)

# ---------------------------------------------------------------------------
# Return Policies
# ---------------------------------------------------------------------------

RETURN_POLICIES: dict[str, ReturnPolicy] = {
    "POL-ELECTRONICS": ReturnPolicy(
        policy_id="POL-ELECTRONICS",
        category="electronics",
        window_days=30,
        conditions=["item unused", "original packaging", "receipt required"],
        exceptions=["defective items: 90-day extended window"],
        refund_type="original_payment",
    ),
    "POL-ACCESSORIES": ReturnPolicy(
        policy_id="POL-ACCESSORIES",
        category="accessories",
        window_days=60,
        conditions=["item in resellable condition"],
        exceptions=[],
        refund_type="original_payment",
    ),
    "POL-GOLD-OVERRIDE": ReturnPolicy(
        policy_id="POL-GOLD-OVERRIDE",
        category="gold_customer",
        window_days=90,
        conditions=["gold tier customer", "case-by-case review"],
        exceptions=["supervisor may extend to 180 days for retention"],
        refund_type="original_payment",
    ),
}

# Map item categories to policies
ITEM_POLICY_MAP: dict[str, str] = {
    "Wireless Headphones": "POL-ELECTRONICS",
    "Bluetooth Speaker": "POL-ELECTRONICS",
    "4K Monitor": "POL-ELECTRONICS",
    "Gaming Console": "POL-ELECTRONICS",
    "Laptop Stand": "POL-ACCESSORIES",
    "Keyboard": "POL-ELECTRONICS",
    "USB-C Cable": "POL-ACCESSORIES",
    "Phone Case": "POL-ACCESSORIES",
    "Monitor Arm": "POL-ACCESSORIES",
}

# ---------------------------------------------------------------------------
# Existing Tickets
# ---------------------------------------------------------------------------

TICKETS: dict[str, SupportTicket] = {
    "TKT-5001": SupportTicket(
        ticket_id="TKT-5001",
        customer_id="CUST-001",
        category=IssueCategory.RETURNS,
        subject="Headphones not working after 2 weeks",
        status="open",
        priority="high",
        notes=["Customer reports intermittent audio dropouts"],
    ),
    "TKT-5002": SupportTicket(
        ticket_id="TKT-5002",
        customer_id="CUST-003",
        category=IssueCategory.BILLING,
        subject="Charged for cancelled order",
        status="open",
        priority="normal",
        notes=["Order ORD-1004 was cancelled but charge appeared on statement"],
    ),
    "TKT-5003": SupportTicket(
        ticket_id="TKT-5003",
        customer_id="CUST-003",
        category=IssueCategory.SHIPPING,
        subject="Where is my order?",
        status="waiting_customer",
        priority="low",
        notes=["Duplicate inquiry — customer has open billing ticket too"],
    ),
    "TKT-5004": SupportTicket(
        ticket_id="TKT-5004",
        customer_id="CUST-005",
        category=IssueCategory.RETURNS,
        subject="Want to return monitors purchased in January",
        status="open",
        priority="high",
        notes=["Gold customer, order outside standard return window"],
    ),
}

# ---------------------------------------------------------------------------
# Fraud signals (for escalation edge case)
# ---------------------------------------------------------------------------

FRAUD_FLAGGED_ORDERS: set[str] = {"ORD-1006"}

# Carrier status lookups (simulated external API)
CARRIER_STATUS: dict[str, dict] = {
    "FX-789456123": {"carrier": "FedEx", "status": "delivered", "delivery_date": "2026-04-10"},
    "1Z-999AA1-0123456784": {"carrier": "UPS", "status": "in_transit", "eta": "2026-04-27"},
    "9400111899223100001234": {"carrier": "USPS", "status": "delivered", "delivery_date": "2026-03-15"},
}

# Carrier that times out (for transient error demo)
TIMEOUT_CARRIERS: set[str] = {"DHL"}
