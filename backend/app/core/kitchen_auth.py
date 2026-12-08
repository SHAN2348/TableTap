from fastapi import Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_kitchen_token

# auto_error=False lets us return our own message instead of FastAPI's default.
# Using HTTPBearer is what makes the Authorize button appear in /docs.
bearer_scheme = HTTPBearer(auto_error=False)


def require_kitchen_header(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> int:
    """For normal HTTP routes: the kitchen token comes in the Authorization header."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Kitchen login required.")
    restaurant_id = decode_kitchen_token(credentials.credentials)
    if restaurant_id is None:
        raise HTTPException(status_code=401, detail="Kitchen login required.")
    return restaurant_id


def check_kitchen_token(token: str | None) -> int | None:
    """For the WebSocket: the token arrives as a query parameter, since browsers can't set headers."""
    if not token:
        return None
    return decode_kitchen_token(token)