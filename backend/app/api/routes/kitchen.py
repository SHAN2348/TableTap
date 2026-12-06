from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.db.database import get_db
from app.realtime.manager import manager
from app.schemas.order import OrderStatusUpdate
from app.services.kitchen import get_orders_since, update_order_status
from app.services.orders import OrderError

router = APIRouter(prefix="/kitchen", tags=["kitchen"])


@router.websocket("/{restaurant_id}/ws")
async def kitchen_socket(websocket: WebSocket, restaurant_id: int):
    await manager.connect(restaurant_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(restaurant_id, websocket)


@router.get("/{restaurant_id}/orders")
def missed_orders(restaurant_id: int, after: int = 0, db: Session = Depends(get_db)):
    """Catch-up call: a reconnecting screen asks for orders after the last one it saw."""
    return get_orders_since(db, restaurant_id, after)


@router.patch("/orders/{order_id}/status")
async def change_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db)):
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