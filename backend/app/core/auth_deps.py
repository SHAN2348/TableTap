from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_admin_token

# HTTPBearer makes the Authorize button appear in /docs, the same as the kitchen routes.
bearer_scheme = HTTPBearer(auto_error=False)


def require_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> int:
    """Return the restaurant id for a valid owner token. Otherwise reject the request."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Owner login required.")
    restaurant_id = decode_admin_token(credentials.credentials)
    if restaurant_id is None:
        raise HTTPException(status_code=401, detail="Owner login required.")
    return restaurant_id