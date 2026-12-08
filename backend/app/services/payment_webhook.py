from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.table_session import TableSession
import app.models  # noqa: F401  loads every model before any query runs

# Once a payment reaches one of these, later events must not change it.
FINAL_STATUSES = {"completed", "failed"}


def apply_cashfree_event(db: Session, event: dict) -> str:
    """
    Apply one payment event that has already passed signature verification.
    Returns a short outcome label, which the route logs.
    """
    data = event.get("data", {})
    order = data.get("order", {})
    payment_info = data.get("payment", {})

    gateway_order_id = order.get("order_id")
    gateway_status = payment_info.get("payment_status")
    if not gateway_order_id or not gateway_status:
        return "ignored: missing fields"

    try:
        payment = (
            db.query(Payment)
            .filter(Payment.gateway_order_id == gateway_order_id)
            .with_for_update()
            .one_or_none()
        )
        if payment is None:
            return "ignored: unknown order"
        if payment.status in FINAL_STATUSES:
            # Gateways may resend an event. The second copy changes nothing.
            return "ignored: already final"

        # Cashfree reports rupees as a decimal. Convert to paise and compare exactly.
        paid_paise = round(float(payment_info.get("payment_amount", 0)) * 100)
        if paid_paise != payment.amount_paise:
            # Never complete a payment for the wrong amount. Leave it pending for review.
            db.rollback()
            return "rejected: amount mismatch"

        payment.gateway_payment_id = str(payment_info.get("cf_payment_id", ""))
        payment.signature_verified = True

        if gateway_status == "SUCCESS":
            payment.status = "completed"
            table_session = (
                db.query(TableSession)
                .filter(TableSession.id == payment.session_id)
                .with_for_update()
                .one()
            )
            table_session.status = "closed"
            table_session.closed_at = datetime.now(timezone.utc)
            outcome = "completed"
        elif gateway_status in {"FAILED", "USER_DROPPED"}:
            # Marking it failed frees the table for a new payment attempt.
            payment.status = "failed"
            outcome = "failed"
        else:
            # Other statuses are not final, so we wait for the next event.
            db.rollback()
            return f"ignored: status {gateway_status}"

        db.commit()
        return outcome
    except Exception:
        db.rollback()
        raise