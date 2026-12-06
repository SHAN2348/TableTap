from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.realtime.manager import manager

router = APIRouter(prefix="/kitchen", tags=["kitchen"])


@router.websocket("/{restaurant_id}/ws")
async def kitchen_socket(websocket: WebSocket, restaurant_id: int):
    await manager.connect(restaurant_id, websocket)
    try:
        # Keep the connection open. The kitchen screen only receives messages,
        # so we wait here until it disconnects.
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(restaurant_id, websocket)