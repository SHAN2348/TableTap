import os

import httpx

from app.core.config import get_required

# The sandbox base URL. Switch to https://api.cashfree.com/pg only for live payments.
CASHFREE_BASE_URL = "https://sandbox.cashfree.com/pg"
# Cashfree's API version, as shown in their docs. Update only after checking the docs.
CASHFREE_API_VERSION = "2025-01-01"
# Where Cashfree sends the customer after payment. Set FRONTEND_URL in .env for other environments.
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


def create_cashfree_order(
    order_id: str,
    amount_paise: int,
    customer_id: str,
    customer_phone: str,
) -> dict:
    """Create an order at Cashfree and return its payment_session_id."""
    # Cashfree takes rupees as a decimal, but we store paise. Convert only here, at the boundary.
    amount_rupees = f"{amount_paise / 100:.2f}"

    headers = {
        "x-client-id": get_required("CASHFREE_CLIENT_ID"),
        "x-client-secret": get_required("CASHFREE_CLIENT_SECRET"),
        "x-api-version": CASHFREE_API_VERSION,
        "Content-Type": "application/json",
        # Same key on a retry returns the same order, so a network blip can't create two.
        "x-idempotency-key": order_id,
    }
    body = {
        "order_id": order_id,
        "order_amount": float(amount_rupees),
        "order_currency": "INR",
        "customer_details": {
            "customer_id": customer_id,
            "customer_phone": customer_phone,
        },
        "order_meta": {
            # {{order_id}} is a placeholder that Cashfree replaces with the real order id.
            "return_url": f"{FRONTEND_URL}/payment-result?order_id={{order_id}}",
        },
    }

    response = httpx.post(
        f"{CASHFREE_BASE_URL}/orders",
        json=body,
        headers=headers,
        timeout=10.0,
    )
    response.raise_for_status()
    return response.json()