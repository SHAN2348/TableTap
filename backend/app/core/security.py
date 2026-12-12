from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import get_required

# Argon2 is deliberately slow, so a stolen password hash is expensive to crack.
password_hasher = PasswordHash.recommended()

ALGORITHM = "HS256"
ADMIN_TOKEN_MINUTES = 60 * 8  # an owner's shift; the owner signs in again after this


def hash_password(plain: str) -> str:
    """Return a salted one-way hash. The plain password is never stored."""
    return password_hasher.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Check a password against its stored hash."""
    return password_hasher.verify(plain, hashed)


def hash_table_pin(pin: str) -> str:
    """Hash a table PIN the same way as a password, so a database leak doesn't reveal it."""
    return password_hasher.hash(pin)


def verify_table_pin(pin: str, hashed: str) -> bool:
    """Check a table PIN against its stored hash. A malformed hash counts as a failed check."""
    try:
        return password_hasher.verify(pin, hashed)
    except Exception:
        return False


def create_admin_token(restaurant_id: int) -> str:
    """Issue a signed token that expires. The role claim stops it working anywhere else."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(restaurant_id),
        "role": "admin",
        "iat": now,
        "exp": now + timedelta(minutes=ADMIN_TOKEN_MINUTES),
    }
    return jwt.encode(payload, get_required("JWT_SECRET"), algorithm=ALGORITHM)


def decode_admin_token(token: str) -> int | None:
    """Return the restaurant id if the token is valid, unexpired, and an admin token. Otherwise None."""
    try:
        payload = jwt.decode(token, get_required("JWT_SECRET"), algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
    if payload.get("role") != "admin":
        return None
    return int(payload["sub"])

# Kitchen login and Websocket

KITCHEN_TOKEN_MINUTES = 60 * 12  # a full service day


def _create_token(restaurant_id: int, role: str, minutes: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(restaurant_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, get_required("JWT_SECRET"), algorithm=ALGORITHM)


def _decode_token(token: str, role: str) -> int | None:
    try:
        payload = jwt.decode(token, get_required("JWT_SECRET"), algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
    if payload.get("role") != role:
        return None
    return int(payload["sub"])


def create_kitchen_token(restaurant_id: int) -> str:
    """A kitchen token opens only the kitchen routes, never the owner's admin routes."""
    return _create_token(restaurant_id, "kitchen", KITCHEN_TOKEN_MINUTES)


def decode_kitchen_token(token: str) -> int | None:
    """Return the restaurant id for a valid kitchen token, otherwise None."""
    return _decode_token(token, "kitchen")



# Table tokens: a customer's short-lived ticket to order at one table.
# The "sub" claim here holds the table id, not a restaurant id.
TABLE_TOKEN_MINUTES = 60 * 3  # covers a typical meal


def create_table_token(table_id: int) -> str:
    """Issue a table token after a correct PIN. It opens only the ordering routes for that table."""
    return _create_token(table_id, "table", TABLE_TOKEN_MINUTES)


def decode_table_token(token: str) -> int | None:
    """Return the table id for a valid table token, otherwise None."""
    return _decode_token(token, "table")