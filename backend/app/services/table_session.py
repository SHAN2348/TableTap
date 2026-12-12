from sqlalchemy.orm import Session

from app.models.restaurant_table import RestaurantTable
from app.models.table_session import TableSession
from app.services.table_pin import TableNotFound


class SessionBlocked(Exception):
    pass


def get_or_open_session(db: Session, table_id: int) -> int:
    """Return the table's open session, or open a new one. A table has at most one open session."""
    try:
        # Lock the table row. Without this, two customers unlocking at the same moment
        # could each open a session, and the table would have two bills.
        table = (
            db.query(RestaurantTable)
            .filter(RestaurantTable.id == table_id)
            .with_for_update()
            .one_or_none()
        )
        if table is None:
            raise TableNotFound("Table not found.")

        open_session = (
            db.query(TableSession)
            .filter(TableSession.table_id == table_id, TableSession.status != "closed")
            .first()
        )
        if open_session is not None:
            if open_session.status == "cash_pending":
                raise SessionBlocked("This table is waiting for payment at the counter.")
            session_id = open_session.id
            db.rollback()  # releases the table lock; nothing changed
            return session_id

        new_session = TableSession(
            restaurant_id=table.restaurant_id,
            table_id=table.id,
            status="active",
        )
        db.add(new_session)
        db.commit()
        return new_session.id
    except Exception:
        db.rollback()
        raise