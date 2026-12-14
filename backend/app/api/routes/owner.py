from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.auth_deps import require_admin
from app.db.database import get_db
from app.services import owner as owner_service
from app.services.orders import OrderError

router = APIRouter(prefix="/owner", tags=["owner"])


@router.get("/floor")
def floor(
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return owner_service.floor_status(db, restaurant_id)


@router.post("/sessions/{session_id}/close-cash")
async def close_cash(
    session_id: int,
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        return await run_in_threadpool(
            owner_service.close_cash_bill, db, session_id, restaurant_id
        )
    except OrderError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/payments/{payment_id}/cancel")
async def cancel_payment(
    payment_id: int,
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        return await run_in_threadpool(
            owner_service.cancel_online_payment, db, payment_id, restaurant_id
        )
    except OrderError as exc:
        raise HTTPException(status_code=400, detail=str(exc))