from sqlalchemy.orm import Session

from app.models.menu_item import MenuItem
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.table_session import TableSession
from app.models.payment import Payment


class OrderError(ValueError):
    """Raised when an order breaks a business rule."""


def place_order(db: Session, session_id: int, items: list[tuple[int, int]]) -> Order:
    """
    Place one order (initial or add-on) inside an open session.
    items is a list of (menu_item_id, quantity) pairs.
    Prices are read from the database here, never from the client.
    """
    if not items:
        raise OrderError("An order needs at least one item.")
    for _, quantity in items:
        if quantity <= 0:
            raise OrderError("Quantity must be at least 1.")

    try:
        # Lock the session row. Another request for the same table
        # waits here until this transaction commits or rolls back.
        table_session = (
            db.query(TableSession)
            .filter(TableSession.id == session_id)
            .with_for_update()
            .one_or_none()
        )
        if table_session is None:
            raise OrderError("Session not found.")
        if table_session.status != "active":
            raise OrderError("This session is no longer accepting orders.")
        pending_payment = (
            db.query(Payment)
            .filter(Payment.session_id == session_id, Payment.status == "pending")
            .first()
        )
        if pending_payment is not None:
            raise OrderError("A payment is in progress for this bill. Orders are closed until it finishes.")

        menu_ids = [menu_id for menu_id, _ in items]
        menu_items = (
            db.query(MenuItem)
            .filter(
                MenuItem.id.in_(menu_ids),
                MenuItem.restaurant_id == table_session.restaurant_id,
                MenuItem.is_available.is_(True),
            )
            .all()
        )
        prices = {item.id: item.price_paise for item in menu_items}

        missing = sorted({mid for mid in menu_ids if mid not in prices})
        if missing:
            raise OrderError(f"Unavailable or unknown menu items: {missing}")

        # The lock makes this check safe: two add-ons can't both see "first order".
        is_add_on = db.query(Order).filter(Order.session_id == session_id).count() > 0

        order = Order(session_id=session_id, is_add_on=is_add_on, kitchen_status="pending")
        db.add(order)
        db.flush()  # assigns order.id without ending the transaction

        for menu_id, quantity in items:
            db.add(
                OrderItem(
                    order_id=order.id,
                    menu_item_id=menu_id,
                    quantity=quantity,
                    unit_price_paise=prices[menu_id],  # snapshot at order time
                )
            )

        db.commit()
        db.refresh(order)
        return order
    except Exception:
        db.rollback()
        raise