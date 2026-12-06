from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.order import OrderCreate
from app.services.orders import OrderError, place_order
from app.services.bill import get_session_bill

router = APIRouter(prefix="/sessions", tags=["orders"])


@router.post("/{session_id}/orders", status_code=201)
def create_order(session_id: int, payload: OrderCreate, db: Session = Depends(get_db)):
    items = [(item.menu_item_id, item.quantity) for item in payload.items]
    try:
        order = place_order(db, session_id, items)
    except OrderError as exc:
        # A business-rule violation is the client's fault, so it's a 400.
        raise HTTPException(status_code=400, detail=str(exc))

    return {
        "id": order.id,
        "session_id": order.session_id,
        "is_add_on": order.is_add_on,
        "kitchen_status": order.kitchen_status,
    }

@router.get("/{session_id}/bill")
def get_bill(session_id: int, db: Session = Depends(get_db)):
    try:
        return get_session_bill(db, session_id)
    except OrderError as exc:
        raise HTTPException(status_code=404, detail=str(exc))