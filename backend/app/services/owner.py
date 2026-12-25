from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.restaurant_table import RestaurantTable
from app.models.table_session import TableSession
from app.services.bill import get_session_bill
from app.services.orders import OrderError


def floor_status(db: Session, restaurant_id: int) -> list[dict]:
    """
    Every table with its latest bill, its running total, the QR token (to build the QR code),
    and the id of any online payment still waiting (so the owner can cancel it).
    """
    tables = (
        db.query(RestaurantTable)
        .filter(RestaurantTable.restaurant_id == restaurant_id)
        .order_by(RestaurantTable.table_number)
        .all()
    )
    result = []
    for table in tables:
        latest = (
            db.query(TableSession)
            .filter(TableSession.table_id == table.id)
            .order_by(TableSession.id.desc())
            .first()
        )
        is_open = latest is not None and latest.status != "closed"

        bill_total = None
        pending_payment_id = None
        if is_open:
            bill_total = get_session_bill(db, latest.id)["total_paise"]
            pending = (
                db.query(Payment)
                .filter(Payment.session_id == latest.id, Payment.status == "pending")
                .first()
            )
            pending_payment_id = pending.id if pending else None

        result.append(
            {
                "table_id": table.id,
                "table_number": table.table_number,
                "qr_token": table.qr_token,
                "session_id": latest.id if latest else None,
                "session_status": latest.status if latest else None,
                "bill_total_paise": bill_total,
                "pending_payment_id": pending_payment_id,
            }
        )
    return result


def close_cash_bill(db: Session, session_id: int, restaurant_id: int) -> dict:
    """Record the bill as paid in cash and close it. Only the owner's own restaurant can do this."""
    try:
        table_session = (
            db.query(TableSession)
            .filter(TableSession.id == session_id)
            .with_for_update()
            .one_or_none()
        )
        if table_session is None or table_session.restaurant_id != restaurant_id:
            raise OrderError("Session not found.")
        if table_session.status == "closed":
            raise OrderError("This bill is already closed.")

        # An online payment still in progress could also pay this bill. Refuse until it is cancelled.
        waiting = (
            db.query(Payment)
            .filter(Payment.session_id == session_id, Payment.status == "pending")
            .first()
        )
        if waiting is not None:
            raise OrderError(
                "An online payment is still waiting for this bill. Cancel it before closing with cash."
            )

        total = get_session_bill(db, session_id)["total_paise"]
        if total <= 0:
            raise OrderError("This bill has no items to pay.")

        db.add(
            Payment(
                session_id=session_id,
                amount_paise=total,
                method="cash",
                status="completed",
                signature_verified=False,
            )
        )
        table_session.status = "closed"
        table_session.closed_at = datetime.now(timezone.utc)
        db.commit()
        return {"session_id": session_id, "amount_paise": total}
    except Exception:
        db.rollback()
        raise


def cancel_online_payment(db: Session, payment_id: int, restaurant_id: int) -> dict:
    """
    Stop waiting for a pending online payment. If the customer still pays it while the bill
    is open, the webhook completes the bill anyway.
    """
    try:
        row = (
            db.query(Payment, TableSession.restaurant_id)
            .join(TableSession, Payment.session_id == TableSession.id)
            .filter(Payment.id == payment_id)
            .with_for_update(of=Payment)
            .one_or_none()
        )
        if row is None or row[1] != restaurant_id:
            raise OrderError("Payment not found.")

        payment = row[0]
        if payment.method != "online" or payment.status != "pending":
            raise OrderError("Only a pending online payment can be cancelled.")

        payment.status = "failed"
        db.commit()
        return {"payment_id": payment.id, "status": payment.status}
    except Exception:
        db.rollback()
        raise