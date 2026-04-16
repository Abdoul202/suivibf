"""WebSocket routes for real-time alerts (F16)."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.auth.security import decode_token

router = APIRouter(tags=["websocket"])

# Active connections per medecin_id
connections: dict[int, list[WebSocket]] = {}


async def broadcast_to_medecin(medecin_id: int, data: dict):
    """Send a message to all active WebSocket connections for a given medecin."""
    for ws in connections.get(medecin_id, []):
        try:
            await ws.send_json(data)
        except Exception:
            pass


@router.websocket("/ws/alertes")
async def ws_alertes(websocket: WebSocket):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001)
        return

    try:
        payload = decode_token(token)
    except Exception:
        await websocket.close(code=4001)
        return

    medecin_id = int(payload.get("sub", 0))
    role = payload.get("role")
    if not medecin_id or role not in ("medecin", "admin"):
        await websocket.close(code=4003)
        return

    await websocket.accept()

    if medecin_id not in connections:
        connections[medecin_id] = []
    connections[medecin_id].append(websocket)

    try:
        while True:
            # Keep connection alive, listen for pings
            await websocket.receive_text()
    except WebSocketDisconnect:
        connections[medecin_id].remove(websocket)
        if not connections[medecin_id]:
            del connections[medecin_id]
