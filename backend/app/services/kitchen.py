from collections import defaultdict

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.menu_item import MenuItem
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.restaurant_table import RestaurantTable
from app.models.table_session import TableSession
from app.services.orders import OrderError

# An order moves forward one step at a time, and never backward.
ALLOWED_TRANSITIONS = {
    "pending": {"preparing"},
    "preparing": {"served"},
    "served": set(),
}


def get_orders_since(db: Session, restaurant_id: int, after_order_id: int) -> list[dict]:
    """
    Return the orders the kitchen screen needs to show:
    every order not yet served, plus any order newer than after_order_id.
    A screen that was offline can't miss a status change this way.
    """
    rows = (
        db.query(Order, RestaurantTable.table_number)
        .join(TableSession, Order.session_id == TableSession.id)
        .join(RestaurantTable, TableSession.table_id == RestaurantTable.id)
        .filter(
            TableSession.restaurant_id == restaurant_id,
            or_(Order.kitchen_status != "served", Order.id > after_order_id),
        )
        .order_by(Order.id)
        .all()
    )
    if not rows:
        return []

    # One query for all the items, instead of one query per order.
    item_rows = (
        db.query(OrderItem, MenuItem.name_en)
        .join(MenuItem, OrderItem.menu_item_id == MenuItem.id)
        .filter(OrderItem.order_id.in_([order.id for order, _ in rows]))
        .order_by(OrderItem.id)
        .all()
    )
    items_by_order = defaultdict(list)
    for item, name_en in item_rows:
        items_by_order[item.order_id].append({"name": name_en, "quantity": item.quantity})

    return [
        {
            "id": order.id,
            "session_id": order.session_id,
            "table_number": table_number,
            "is_add_on": order.is_add_on,
            "kitchen_status": order.kitchen_status,
            "items": items_by_order[order.id],
        }
        for order, table_number in rows
    ]


def update_order_status(db: Session, order_id: int, new_status: str):
    """Move one order to its next status. Returns the order and its restaurant id."""
    try:
        row = (
            db.query(Order, TableSession.restaurant_id)
            .join(TableSession, Order.session_id == TableSession.id)
            .filter(Order.id == order_id)
            # Lock only the orders row. Locking the joined table too is unnecessary.
            .with_for_update(of=Order)
            .one_or_none()
        )
        if row is None:
            raise OrderError("Order not found.")

        order, restaurant_id = row
        if new_status not in ALLOWED_TRANSITIONS.get(order.kitchen_status, set()):
            raise OrderError(
                f"Cannot move an order from '{order.kitchen_status}' to '{new_status}'."
            )

        order.kitchen_status = new_status
        db.commit()
        db.refresh(order)
        return order, restaurant_id
    except Exception:
        db.rollback()
        raise