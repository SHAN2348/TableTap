from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.table_auth import require_table_session
from app.db.database import get_db
from app.realtime.manager import manager
from app.schemas.service_request import ServiceRequestCreate
from app.services import service_requests as service_request_service
from app.services.orders import OrderError

router = APIRouter(prefix="/sessions", tags=["service requests"])


@router.post("/{session_id}/service-requests", status_code=201)
async def request_service(
    session_id: int,
    payload: ServiceRequestCreate,
    db: Session = Depends(get_db),
    _: int = Depends(require_table_session),
):
    try:
        request = await run_in_threadpool(
            service_request_service.create_service_request, db, session_id, payload.request_type
        )
    except OrderError as exc:
        status = 404 if "not found" in str(exc) else 400
        raise HTTPException(status_code=status, detail=str(exc))

    # Tell the kitchen screen, so staff see it straight away.
    await manager.broadcast(
        request.restaurant_id,
        {
            "event": "service_request",
            "request_id": request.id,
            "table_id": request.table_id,
            "request_type": request.request_type,
        },
    )
    return {"id": request.id, "request_type": request.request_type, "status": request.status}