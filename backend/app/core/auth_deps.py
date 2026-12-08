from fastapi import Header, HTTPException

from app.core.security import decode_admin_token


def require_admin(authorization: str | None = Header(default=None)) -> int:
    """Return the restaurant id for a valid admin token. Otherwise reject the request."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Login required.")

    restaurant_id = decode_admin_token(authorization.removeprefix("Bearer ").strip())
    if restaurant_id is None:
        raise HTTPException(status_code=401, detail="Login required.")
    return restaurant_id