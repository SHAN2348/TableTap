from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.menu_item import MenuItem
from app.models.order import Order
from app.models.order_item import OrderItem


def list_session_orders(db: Session, session_id: int) -> list[dict]:
    """The customer's view of this bill: each order and its kitchen status. Prices are on the bill, not here."""
    orders = db.query(Order).filter(Order.session_id == session_id).order_by(Order.id).all()
    if not orders:
        return []

    rows = (
        db.query(OrderItem, MenuItem.name_en)
        .join(MenuItem, OrderItem.menu_item_id == MenuItem.id)
        .filter(OrderItem.order_id.in_([o.id for o in orders]))
        .order_by(OrderItem.id)
        .all()
    )
    items_by_order = defaultdict(list)
    for item, name_en in rows:
        items_by_order[item.order_id].append({"name": name_en, "quantity": item.quantity})

    return [
        {
            "id": o.id,
            "is_add_on": o.is_add_on,
            "kitchen_status": o.kitchen_status,
            "items": items_by_order[o.id],
        }
        for o in orders
    ]