from typing import Literal, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from connexion_manager import ConnectionManager
from pydantic import BaseModel, ValidationError

app = FastAPI()
manager = ConnectionManager()


class State(BaseModel):
    x: int
    y: int


class CursorMessage(BaseModel):
    type: Literal["cursor_position"]
    username: str
    state: Optional[State]


async def sendAllPositions():
    await manager.broadcast(
        [user.to_dict() for _, user in manager.active_connections.items()],
    )


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    print("connexion started")
    try:
        while True:
            raw = await websocket.receive_json()
            try:
                message = CursorMessage.model_validate(raw)
            except ValidationError as e:
                continue

            match message.type:
                case "cursor_position":
                    manager.active_connections[websocket].updateUsername(
                        message.username
                    )
                    if message.state:
                        manager.active_connections[websocket].state.updatePosition(
                            message.state.x, message.state.y
                        )
                    await sendAllPositions()
                case _:
                    pass

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await sendAllPositions()

    except Exception as e:
        manager.disconnect(websocket)
        await sendAllPositions()
        print(str(e))
