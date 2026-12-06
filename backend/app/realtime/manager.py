import asyncio
from collections import defaultdict

from fastapi import WebSocket


class KitchenConnectionManager:
    """Tracks open kitchen screens per restaurant and pushes messages to them."""

    def __init__(self):
        self._connections: dict[int, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, restaurant_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections[restaurant_id].add(websocket)

    async def disconnect(self, restaurant_id: int, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections[restaurant_id].discard(websocket)

    async def broadcast(self, restaurant_id: int, message: dict) -> None:
        # Copy the set under the lock, then send without holding it.
        # A slow screen should never block the others.
        async with self._lock:
            targets = list(self._connections.get(restaurant_id, ()))

        dead = []
        for websocket in targets:
            try:
                await websocket.send_json(message)
            except Exception:
                dead.append(websocket)

        # Drop screens that failed, such as a tablet that closed its browser.
        for websocket in dead:
            await self.disconnect(restaurant_id, websocket)


# One shared instance for the whole app. Every route imports this same object.
manager = KitchenConnectionManager()