"""WebSocket Connection Manager and real-time protocol dispatcher for Marlow AI."""

import json
import logging
from typing import Any, Dict, List, Set
from fastapi import WebSocket, WebSocketDisconnect
from marlow.core.bus import global_bus

logger = logging.getLogger("marlow.server.websocket")


class WebSocketConnectionManager:
    """Manages active WebSocket connections from 2D Minecraft HQ Client and Web Dashboard."""

    def __init__(self) -> None:
        self.active_connections: Set[WebSocket] = set()
        self._subscribe_to_event_bus()

    def _subscribe_to_event_bus(self) -> None:
        """Forward all internal EventBus events to connected WebSocket clients."""
        global_bus.subscribe("*", self._on_bus_event)

    async def _on_bus_event(self, event_data: Dict[str, Any]) -> None:
        """Broadcast event to all connected clients."""
        await self.broadcast(event_data)

    async def connect(self, websocket: WebSocket) -> None:
        """Accept connection and register client."""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket client connected. Active: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove disconnected client."""
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket client disconnected. Active: {len(self.active_connections)}")

    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket) -> None:
        """Send message directly to a single client."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.warning(f"Error sending message to client: {e}")

    async def broadcast(self, message: Dict[str, Any]) -> None:
        """Broadcast message to all active WebSocket clients."""
        if not self.active_connections:
            return

        dead_connections = set()
        payload = message if "v" in message else {"v": 1, **message}

        for conn in list(self.active_connections):
            try:
                await conn.send_json(payload)
            except Exception:
                dead_connections.add(conn)

        for dead in dead_connections:
            self.active_connections.discard(dead)


ws_manager = WebSocketConnectionManager()
