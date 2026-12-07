import uuid

from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.table_session import TableSession
from app.services.bill import get_session_bill
from app.services.cashfree import create_cashfree_order
from app.services.orders import OrderError


def start_online_payment(db: Session, session_id: int, customer_phone: str) -> dict:
    """Record a pending online payment for the running bill and open a Cashfree session."""
    try:
        # Lock the session so it can't close or take new orders while we read the total.
        table_session = (
            db.query(TableSession)
            .filter(TableSession.id == session_id)
            .with_for_update()
            .one_or_none()
        )
        if table_session is None:
            raise OrderError("Session not found.")
        if table_session.status != "active":
            raise OrderError("Only an active session can be paid.")
        pending_payment = (
            db.query(Payment)
            .filter(Payment.session_id == session_id, Payment.status == "pending")
            .first()
        )
        if pending_payment is not None:
            raise OrderError("A payment is already in progress for this bill.")

        # The amount comes from the server's own calculation, never from the client.
        total_paise = get_session_bill(db, session_id)["total_paise"]
        if total_paise <= 0:
            raise OrderError("Nothing to pay yet.")

        # Our own unique order id, sent to Cashfree and stored for matching webhooks later.
        gateway_order_id = f"TT-{uuid.uuid4().hex[:24]}"
        payment = Payment(
            session_id=session_id,
            amount_paise=total_paise,
            method="online",
            status="pending",
            gateway_order_id=gateway_order_id,
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
    except Exception:
        db.rollback()
        raise

    # Call the gateway outside the lock, so a slow network call doesn't block other requests.
    try:
        gateway = create_cashfree_order(
            order_id=gateway_order_id,
            amount_paise=total_paise,
            customer_id=f"table-{session_id}",
            customer_phone=customer_phone,
        )
    except Exception:
        # The gateway failed, so the payment can never complete. Record that honestly.
        payment.status = "failed"
        db.commit()
        raise

    return {
        "payment_id": payment.id,
        "gateway_order_id": gateway_order_id,
        "payment_session_id": gateway["payment_session_id"],
        "amount_paise": total_paise,
    }