import threading
import uuid

from app.db.database import SessionLocal
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.restaurant_table import RestaurantTable
from app.models.table_session import TableSession
from app.core.security import hash_table_pin
from app.services.orders import place_order
# Load every model so SQLAlchemy can resolve all foreign keys.
from app.models.restaurant import Restaurant  # noqa: F401
from app.models.menu_item import MenuItem  # noqa: F401



def make_fresh_session():
    """Create a new table and an active session, so each test run starts clean."""
    db = SessionLocal()
    try:
        token = uuid.uuid4().hex
        table = RestaurantTable(
            restaurant_id=1,
            table_number=f"TEST-{token[:8]}",
            qr_token=token,
            pin_hash=hash_table_pin("0000"),
            status="occupied",
        )
        db.add(table)
        db.flush()
        table_session = TableSession(restaurant_id=1, table_id=table.id, status="active")
        db.add(table_session)
        db.commit()
        return table.id, table_session.id
    finally:
        db.close()


def cleanup(table_id, session_id):
    """Remove the rows this test created, so the dev database stays tidy."""
    db = SessionLocal()
    try:
        order_ids = [o.id for o in db.query(Order).filter(Order.session_id == session_id)]
        db.query(OrderItem).filter(OrderItem.order_id.in_(order_ids)).delete(synchronize_session=False)
        db.query(Order).filter(Order.session_id == session_id).delete(synchronize_session=False)
        db.query(TableSession).filter(TableSession.id == session_id).delete(synchronize_session=False)
        db.query(RestaurantTable).filter(RestaurantTable.id == table_id).delete(synchronize_session=False)
        db.commit()
    finally:
        db.close()


def test_simultaneous_first_orders_yield_exactly_one_first_order():
    table_id, session_id = make_fresh_session()
    results = []
    errors = []
    start = threading.Barrier(2)  # both threads wait here, then start together

    def place_one_order():
        db = SessionLocal()
        try:
            start.wait()
            order = place_order(db, session_id, [(1, 1)])
            results.append(order.is_add_on)
        except Exception as exc:
            errors.append(exc)
        finally:
            db.close()

    threads = [threading.Thread(target=place_one_order) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    try:
        assert not errors, errors
        # One order must be the first (False), the other an add-on (True).
        assert sorted(results) == [False, True]
    finally:
        cleanup(table_id, session_id)