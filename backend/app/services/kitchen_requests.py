from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.restaurant_table import RestaurantTable
from app.models.service_request import ServiceRequest
from app.services.orders import OrderError


def list_open_requests(db: Session, restaurant_id: int) -> list[dict]:
    """Every service request the kitchen still needs to act on, oldest first."""
    rows = (
        db.query(ServiceRequest, RestaurantTable.table_number)
        .join(RestaurantTable, ServiceRequest.table_id == RestaurantTable.id)
        .filter(ServiceRequest.restaurant_id == restaurant_id, ServiceRequest.status == "open")
        .order_by(ServiceRequest.id)
        .all()
    )
    return [
        {
            "id": request.id,
            "table_id": request.table_id,
            "table_number": table_number,
            "request_type": request.request_type,
            "status": request.status,
        }
        for request, table_number in rows
    ]


def resolve_request(db: Session, request_id: int) -> ServiceRequest:
    """Mark a service request resolved. Resolving an already resolved request changes nothing."""
    try:
        request = (
            db.query(ServiceRequest)
            .filter(ServiceRequest.id == request_id)
            .with_for_update()
            .one_or_none()
        )
        if request is None:
            raise OrderError("Service request not found.")
        if request.status == "resolved":
            return request

        request.status = "resolved"
        request.resolved_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(request)
        return request
    except Exception:
        db.rollback()
        raise