from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import create_table_token, verify_table_pin
from app.models.restaurant_table import RestaurantTable

# After this many wrong PINs in a row, the table locks.
MAX_FAILED_ATTEMPTS = 5
# How long a locked table refuses every PIN.
LOCK_MINUTES = 15


class TableNotFound(Exception):
    pass


class WrongPin(Exception):
    pass


class TableLocked(Exception):
    def __init__(self, seconds_left: int):
        super().__init__("Table is locked.")
        self.seconds_left = seconds_left


def _as_utc(value: datetime) -> datetime:
    # SQLite can return naive datetimes. Postgres returns aware ones. Treat naive as UTC.
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def unlock_table(db: Session, qr_token: str, pin: str) -> str:
    """Check a table PIN and return a table token. Counts wrong attempts and locks after too many."""
    try:
        # Lock the table row. Without this, two guesses sent at the same moment could both
        # read the counter before either one increments it, and skip the limit.
        table = (
            db.query(RestaurantTable)
            .filter(RestaurantTable.qr_token == qr_token)
            .with_for_update()
            .one_or_none()
        )
        if table is None:
            raise TableNotFound("Table not found.")

        now = datetime.now(timezone.utc)
        if table.locked_until is not None and _as_utc(table.locked_until) > now:
            # Refuse before checking the PIN, so even a correct PIN can't get through a lock.
            seconds_left = int((_as_utc(table.locked_until) - now).total_seconds())
            db.rollback()
            raise TableLocked(seconds_left)

        if verify_table_pin(pin, table.pin_hash):
            table.failed_pin_attempts = 0
            table.locked_until = None
            db.commit()
            return create_table_token(table.id)

        table.failed_pin_attempts += 1
        if table.failed_pin_attempts >= MAX_FAILED_ATTEMPTS:
            table.locked_until = now + timedelta(minutes=LOCK_MINUTES)
            table.failed_pin_attempts = 0
        db.commit()
        raise WrongPin("Wrong PIN.")
    except (TableNotFound, TableLocked, WrongPin):
        raise
    except Exception:
        db.rollback()
        raise