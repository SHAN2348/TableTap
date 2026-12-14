import json
import sys
import time
import uuid

import httpx

from app.core.config import get_required
from app.services.webhook_signature import compute_signature

URL = "http://127.0.0.1:8000/api/webhooks/cashfree"


def build_body(order_id: str, amount_rupees: str, status: str) -> dict:
    # Same shape as Cashfree's documented payment webhook.
    return {
        "data": {
            "order": {"order_id": order_id, "order_amount": float(amount_rupees), "order_currency": "INR"},
            "payment": {
                "cf_payment_id": f"TEST-{uuid.uuid4().hex[:12]}",
                "payment_status": status,
                "payment_amount": float(amount_rupees),
                "payment_currency": "INR",
            },
        },
        "event_time": "2026-12-07T22:50:00+05:30",
        "type": "PAYMENT_SUCCESS_WEBHOOK" if status == "SUCCESS" else "PAYMENT_FAILED_WEBHOOK",
    }


def main():
    if len(sys.argv) != 4:
        print("usage: python -m scripts.send_test_webhook <gateway_order_id> <amount_rupees> <SUCCESS|FAILED>")
        sys.exit(1)

    order_id, amount, status = sys.argv[1], sys.argv[2], sys.argv[3]
    # Serialize once. The signature covers these exact bytes, and so does the request.
    raw = json.dumps(build_body(order_id, amount, status), separators=(",", ":")).encode("utf-8")
    timestamp = str(int(time.time() * 1000))
    signature = compute_signature(timestamp, raw, get_required("CASHFREE_CLIENT_SECRET"))

    response = httpx.post(
        URL,
        content=raw,
        headers={
            "Content-Type": "application/json",
            "x-webhook-timestamp": timestamp,
            "x-webhook-signature": signature,
        },
        timeout=10.0,
    )
    print(response.status_code, response.text)


if __name__ == "__main__":
    main()