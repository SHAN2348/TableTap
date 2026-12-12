from sqlalchemy.orm import Session

from app.models.service_request import ServiceRequest
from app.models.table_session import TableSession
from app.services.orders import OrderError


def create_service_request(db: Session, session_id: int, request_type: str) -> ServiceRequest:
    """Ask staff for water, cleaning, or a waiter. A repeat tap while the same request is open returns that request."""
    try:
        # Lock the session row, so two quick taps can't both create a request.
        table_session = (
            db.query(TableSession)
            .filter(TableSession.id == session_id)
            .with_for_update()
            .one_or_none()
        )
        if table_session is None:
            raise OrderError("Session not found.")
        if table_session.status == "closed":
            raise OrderError("This table's bill is closed.")

        existing = (
            db.query(ServiceRequest)
            .filter(
                ServiceRequest.table_id == table_session.table_id,
                ServiceRequest.request_type == request_type,
                ServiceRequest.status == "open",
            )
            .first()
        )
        if existing is not None:
            db.rollback()  # nothing changed; this also releases the lock
            return existing

        request = ServiceRequest(
            restaurant_id=table_session.restaurant_id,
            table_id=table_session.table_id,
            request_type=request_type,
            status="open",
        )
        db.add(request)
        db.commit()
        db.refresh(request)
        return request
    except Exception:
        db.rollback()
        raise