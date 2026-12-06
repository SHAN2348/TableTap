from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.order import OrderCreate
from app.services.orders import OrderError, place_order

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