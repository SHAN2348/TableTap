from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.table_auth import require_table_session
from app.db.database import get_db
from app.models.table_session import TableSession
from app.realtime.manager import manager
from app.schemas.order import OrderCreate
from app.services.bill import get_session_bill
from app.services.orders import OrderError, place_order
from app.services.session_orders import list_session_orders

router = APIRouter(prefix="/sessions", tags=["orders"])


@router.post("/{session_id}/orders", status_code=201)
async def create_order(
    session_id: int,
    payload: OrderCreate,
    db: Session = Depends(get_db),
    _: int = Depends(require_table_session),
):
    items = [(item.menu_item_id, item.quantity) for item in payload.items]
    try:
        # place_order does blocking database work, so it runs in a thread.
        # This keeps the event loop free for WebSocket traffic.
        order = await run_in_threadpool(place_order, db, session_id, items)
    except OrderError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # Only after place_order has committed do we tell the kitchen.
    restaurant_id = (
        db.query(TableSession.restaurant_id).filter(TableSession.id == session_id).scalar()
    )
    await manager.broadcast(
        restaurant_id,
        {
            "event": "new_order",
            "order_id": order.id,
            "session_id": order.session_id,
            "is_add_on": order.is_add_on,
            "kitchen_status": order.kitchen_status,
        },
    )

    return {
        "id": order.id,
        "session_id": order.session_id,
        "is_add_on": order.is_add_on,
        "kitchen_status": order.kitchen_status,
    }


@router.get("/{session_id}/orders")
def my_orders(
    session_id: int,
    db: Session = Depends(get_db),
    _: int = Depends(require_table_session),
):
    """The order tracker: every order on this bill and where it is in the kitchen."""
    return list_session_orders(db, session_id)


@router.get("/{session_id}/bill")
def get_bill(
    session_id: int,
    db: Session = Depends(get_db),
    _: int = Depends(require_table_session),
):
    try:
        return get_session_bill(db, session_id)
    except OrderError as exc:
        raise HTTPException(status_code=404, detail=str(exc))