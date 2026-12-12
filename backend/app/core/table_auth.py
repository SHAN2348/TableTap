from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_table_token
from app.db.database import get_db
from app.models.table_session import TableSession

# Its own scheme, so the Authorize button in /docs shows the table login separately from kitchen.
table_bearer_scheme = HTTPBearer(auto_error=False)


def require_table_session(
    session_id: int,
    credentials: HTTPAuthorizationCredentials | None = Depends(table_bearer_scheme),
    db: Session = Depends(get_db),
) -> int:
    """For ordering and payment routes. The table token must belong to the table that owns this session."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Table login required.")
    table_id = decode_table_token(credentials.credentials)
    if table_id is None:
        raise HTTPException(status_code=401, detail="Table login required.")

    owner_table_id = db.query(TableSession.table_id).filter(TableSession.id == session_id).scalar()
    if owner_table_id is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    if owner_table_id != table_id:
        raise HTTPException(status_code=403, detail="This table login is for a different table.")
    return session_id