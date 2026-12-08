from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.kitchen_auth import check_kitchen_token, require_kitchen_header
from app.db.database import get_db
from app.models.order import Order
from app.models.table_session import TableSession
from app.realtime.manager import manager
from app.schemas.order import OrderStatusUpdate
from app.services.kitchen import get_orders_since, update_order_status
from app.services.orders import OrderError

router = APIRouter(prefix="/kitchen", tags=["kitchen"])


@router.websocket("/{restaurant_id}/ws")
async def kitchen_socket(
    websocket: WebSocket,
    restaurant_id: int,
    token: str | None = Query(default=None),
):
    if check_kitchen_token(token) != restaurant_id:
        # Accept first, then close, so the browser receives the 1008 close code.
        await websocket.accept()
        await websocket.close(code=1008)
        return

    await manager.connect(restaurant_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(restaurant_id, websocket)


@router.get("/{restaurant_id}/orders")
def missed_orders(
    restaurant_id: int,
    after: int = 0,
    token_restaurant: int = Depends(require_kitchen_header),
    db: Session = Depends(get_db),
):
    if restaurant_id != token_restaurant:
        raise HTTPException(status_code=403, detail="Wrong restaurant for this login.")
    return get_orders_since(db, restaurant_id, after)


@router.patch("/orders/{order_id}/status")
async def change_status(
    order_id: int,
    payload: OrderStatusUpdate,
    token_restaurant: int = Depends(require_kitchen_header),
    db: Session = Depends(get_db),
):
    # Check ownership before changing anything. A rejected request must not modify the order.
    owner_restaurant = (
        db.query(TableSession.restaurant_id)
        .join(Order, Order.session_id == TableSession.id)
        .filter(Order.id == order_id)
        .scalar()
    )
    if owner_restaurant is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    if owner_restaurant != token_restaurant:
        raise HTTPException(status_code=403, detail="This order belongs to another restaurant.")

    try:
        order, restaurant_id = await run_in_threadpool(
            update_order_status, db, order_id, payload.kitchen_status
        )
    except OrderError as exc:
        status = 404 if "not found" in str(exc) else 400
        raise HTTPException(status_code=status, detail=str(exc))

    await manager.broadcast(
        restaurant_id,
        {
            "event": "status_changed",
            "order_id": order.id,
            "kitchen_status": order.kitchen_status,
        },
    )
    return {"id": order.id, "kitchen_status": order.kitchen_status}