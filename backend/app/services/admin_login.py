from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.restaurant import Restaurant

# After this many wrong passwords in a row, owner login locks.
MAX_FAILED_LOGINS = 5
# How long a locked owner account refuses every login.
LOGIN_LOCK_MINUTES = 15


class AdminLoginFailed(Exception):
    """One error for every failure, so the caller can't tell the cases apart."""


def _as_utc(value: datetime) -> datetime:
    # SQLite can return naive datetimes. Postgres returns aware ones. Treat naive as UTC.
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def _password_ok(plain: str, stored_hash: str) -> bool:
    try:
        return verify_password(plain, stored_hash)
    except Exception:
        # A malformed stored hash counts as a failed login, never a crash.
        return False


def check_admin_login(db: Session, owner_email: str, password: str) -> int:
    """Return the restaurant id for a correct login. Count wrong passwords and lock after too many."""
    try:
        # Lock the row, so two wrong guesses sent together can't both skip the counter.
        restaurant = (
            db.query(Restaurant)
            .filter(Restaurant.owner_email == owner_email)
            .with_for_update()
            .one_or_none()
        )
        if restaurant is None:
            raise AdminLoginFailed()

        now = datetime.now(timezone.utc)
        if restaurant.login_locked_until is not None and _as_utc(restaurant.login_locked_until) > now:
            # Refuse before checking the password, so even the right password can't get through a lock.
            raise AdminLoginFailed()

        if _password_ok(password, restaurant.password_hash):
            restaurant.failed_login_attempts = 0
            restaurant.login_locked_until = None
            db.commit()
            return restaurant.id

        restaurant.failed_login_attempts += 1
        if restaurant.failed_login_attempts >= MAX_FAILED_LOGINS:
            restaurant.login_locked_until = now + timedelta(minutes=LOGIN_LOCK_MINUTES)
            restaurant.failed_login_attempts = 0
        db.commit()
        raise AdminLoginFailed()
    except AdminLoginFailed:
        raise
    except Exception:
        db.rollback()
        raise