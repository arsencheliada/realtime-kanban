from fastapi import WebSocket


class ConnectionManager:
    """Keeps open WebSocket connections and fans out board events to all of them."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()

    @property
    def online(self) -> int:
        return len(self._connections)

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.add(websocket)
        await self.broadcast({"type": "presence", "online": self.online})

    async def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)
        await self.broadcast({"type": "presence", "online": self.online})

    async def broadcast(self, message: dict) -> None:
        dead: list[WebSocket] = []
        for connection in list(self._connections):
            try:
                await connection.send_json(message)
            except Exception:
                dead.append(connection)
        for connection in dead:
            self._connections.discard(connection)


manager = ConnectionManager()
