import uuid

from fastapi import WebSocket
from starlette.websockets import WebSocketState


class State:
    def __init__(self):
        self.x = 0
        self.y = 0

    def updatePosition(self, x: int, y: int):
        self.x = x
        self.y = y

    def to_dict(self):
        return {"x": self.x, "y": self.y}


class User:
    def __init__(self):
        self.username = ""
        self.uuid = uuid.uuid4()
        self.state = State()

    def updateUsername(self, username: str):
        self.username = username

    def to_dict(self):
        return {
            "username": self.username,
            "uuid": str(self.uuid),
            "state": self.state.to_dict(),
        }


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[WebSocket, User] = {}

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[websocket] = User()

    def disconnect(self, websocket: WebSocket):
        self.active_connections.pop(websocket, None)

    # async def send_message(self, websocket: WebSocket, message: dict):
    #     if WebSocketState.CONNECTED == websocket.client_state:
    #         await websocket.send_json(message)

    async def broadcast(self, message: dict):
        for websocket, _ in self.active_connections.items():
            if WebSocketState.CONNECTED == websocket.client_state:
                await websocket.send_json(message)
