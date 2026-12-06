from sqlalchemy.orm import Session

from app.models.menu_item import MenuItem
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.table_session import TableSession
from app.services.billing import calculate_bill_total, calculate_line_total
from app.services.orders import OrderError


def get_session_bill(db: Session, session_id: int) -> dict:
    """Return every line in the session and the running total, in paise."""
    table_session = (
        db.query(TableSession).filter(TableSession.id == session_id).one_or_none()
    )
    if table_session is None:
        raise OrderError("Session not found.")

    rows = (
        db.query(OrderItem, MenuItem.name_en)
        .join(Order, OrderItem.order_id == Order.id)
        .join(MenuItem, OrderItem.menu_item_id == MenuItem.id)
        .filter(Order.session_id == session_id)
        .order_by(Order.id, OrderItem.id)
        .all()
    )

    lines = [
        {
            "name": name_en,
            "quantity": item.quantity,
            "unit_price_paise": item.unit_price_paise,
            "line_total_paise": calculate_line_total(item.unit_price_paise, item.quantity),
        }
        for item, name_en in rows
    ]

    return {
        "session_id": session_id,
        "status": table_session.status,
        "lines": lines,
        "total_paise": calculate_bill_total([line["line_total_paise"] for line in lines]),
    }