"""Real-Time WebSocket Client connecting the 2D Minecraft HQ Game to the Marlow AI Server."""

import asyncio
import json
import logging
import threading
import time
from typing import Any, Callable, Dict, List, Optional
import websockets

from marlow.game.agents_manager import agents_manager
from marlow.server.protocol import AgentState

logger = logging.getLogger("marlow.game.net_client")


class VoxelNetworkClient:
    """Asynchronous client running in background thread synchronizing 2D Minecraft HQ with AI Server."""

    def __init__(self, ws_url: str = "ws://127.0.0.1:8000/ws") -> None:
        self.ws_url = ws_url
        self.is_connected: bool = False
        self.should_run: bool = True
        self._thread: Optional[threading.Thread] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._ws: Optional[Any] = None
        self._send_queue: asyncio.Queue = None  # type: ignore

        # Local cached state from backend
        self.cached_tasks: Dict[str, Any] = {}
        self.cached_decisions: Dict[str, Any] = {}
        self.cached_goals: Dict[str, Any] = {}
        self.cached_metrics: Dict[str, Any] = {}

        # Event callbacks
        self._callbacks: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}

    def on(self, event_type: str, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Register a callback for specific event type."""
        if event_type not in self._callbacks:
            self._callbacks[event_type] = []
        self._callbacks[event_type].append(callback)

    def _trigger_callbacks(self, event_type: str, data: Dict[str, Any]) -> None:
        for cb in self._callbacks.get(event_type, []):
            try:
                cb(data)
            except Exception as e:
                logger.error(f"Error in net callback {event_type}: {e}")

    def start(self) -> None:
        """Start network thread."""
        if self._thread and self._thread.is_alive():
            return
        self.should_run = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True, name="VoxelNetClientThread")
        self._thread.start()
        logger.info(f"Voxel Network Client thread started for {self.ws_url}")

    def stop(self) -> None:
        """Stop network thread."""
        self.should_run = False
        if self._loop and self._loop.is_running():
            self._loop.call_soon_threadsafe(self._loop.stop)
        if self._thread:
            self._thread.join(timeout=1.0)
        self.is_connected = False
        logger.info("Voxel Network Client stopped.")

    def _run_loop(self) -> None:
        """Background thread event loop."""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._send_queue = asyncio.Queue()

        self._loop.run_until_complete(self._connection_manager())

    async def _connection_manager(self) -> None:
        """Manages persistent connection with exponential backoff retry."""
        retry_delay = 1.0
        while self.should_run:
            try:
                logger.info(f"Connecting to {self.ws_url}...")
                async with websockets.connect(self.ws_url) as ws:
                    self._ws = ws
                    self.is_connected = True
                    retry_delay = 1.0
                    logger.info("Connected to Marlow AI Server.")

                    # Send handshake
                    await self._send_json({
                        "v": 1,
                        "type": "hello",
                        "payload": {"client": "3D_Voxel_HQ", "version": "1.0.0"},
                    })

                    # Run reader and writer concurrently
                    reader_task = asyncio.create_task(self._read_messages(ws))
                    writer_task = asyncio.create_task(self._write_messages(ws))

                    done, pending = await asyncio.wait(
                        [reader_task, writer_task],
                        return_when=asyncio.FIRST_COMPLETED,
                    )

                    for task in pending:
                        task.cancel()

            except Exception as e:
                self.is_connected = False
                logger.debug(f"Connection error: {e}. Retrying in {retry_delay:.1f}s...")
                await asyncio.sleep(retry_delay)
                retry_delay = min(retry_delay * 1.5, 10.0)

    async def _read_messages(self, ws: Any) -> None:
        """Receive and route incoming server messages."""
        async for message in ws:
            try:
                data = json.loads(message)
                self._dispatch_message(data)
            except Exception as err:
                logger.warning(f"Error handling message: {err}")

    async def _write_messages(self, ws: Any) -> None:
        """Send queued outgoing messages to server."""
        while self.should_run and self.is_connected:
            msg = await self._send_queue.get()
            try:
                await ws.send(json.dumps(msg))
            except Exception as e:
                logger.warning(f"Error sending message: {e}")
                break

    def _dispatch_message(self, data: Dict[str, Any]) -> None:
        """Handle incoming message envelope and update 2D game entities."""
        msg_type = data.get("type", "")
        payload = data.get("payload", {})

        # 1. Full Snapshot
        if msg_type == "snapshot":
            agents_list = payload.get("agents", [])
            for a in agents_list:
                state_str = a.get("state", "idle")
                try:
                    st = AgentState(state_str)
                except ValueError:
                    st = AgentState.IDLE
                agents_manager.sync_agent_state(
                    agent_id=a["id"],
                    state=st,
                    task_id=a.get("task_id"),
                    activity=a.get("activity"),
                )

            # Update cached tasks
            for t in payload.get("tasks", []):
                self.cached_tasks[t["id"]] = t

            # Update cached decisions
            for d in payload.get("decisions", []):
                self.cached_decisions[d["id"]] = d

            self.cached_metrics = payload.get("metrics", {})
            self._trigger_callbacks("snapshot", payload)

        # 2. Agent State / Upsert
        elif msg_type in ("agent.state", "agent.upsert"):
            agent_id = payload.get("agent_id") or data.get("agent_id")
            if agent_id:
                state_str = payload.get("state") or data.get("state", "idle")
                activity = payload.get("activity") or data.get("activity")
                task_id = payload.get("task_id") or data.get("task_id")
                try:
                    st = AgentState(state_str)
                except ValueError:
                    st = AgentState.IDLE
                agents_manager.sync_agent_state(
                    agent_id=agent_id,
                    state=st,
                    task_id=task_id,
                    activity=activity,
                )
            self._trigger_callbacks("agent.state", payload)

        # 3. Model Changed
        elif msg_type == "agent.model_changed":
            agent_id = payload.get("agent_id")
            new_model = payload.get("model")
            if agent_id:
                char = agents_manager.get_agent(agent_id)
                if char:
                    char.assigned_model = new_model
                    char._update_nameplate_text()
            self._trigger_callbacks("agent.model_changed", payload)

        # 4. Task Upsert / Created / Done
        elif msg_type in ("task.upsert", "task.created", "task.done"):
            task_data = payload.get("task", payload)
            if "id" in task_data:
                self.cached_tasks[task_data["id"]] = task_data
            self._trigger_callbacks("task.upsert", task_data)

        # 5. Decision Upsert / Answered
        elif msg_type in ("decision.upsert", "decision.answered"):
            dec_data = payload.get("decision", payload)
            if "id" in dec_data:
                self.cached_decisions[dec_data["id"]] = dec_data
            self._trigger_callbacks("decision.upsert", dec_data)

        # Generic callback dispatch
        self._trigger_callbacks(msg_type, payload)

    async def _send_json(self, data: Dict[str, Any]) -> None:
        """Enqueue message for sending."""
        if self._send_queue:
            await self._send_queue.put(data)

    def send(self, msg_type: str, payload: Dict[str, Any]) -> None:
        """Thread-safe public method to send a message to server."""
        if self._loop and self._send_queue:
            msg = {"v": 1, "type": msg_type, "payload": payload}
            self._loop.call_soon_threadsafe(self._send_queue.put_nowait, msg)

    def submit_goal(self, title: str, prompt: Optional[str] = None) -> None:
        """Submit a project goal from an in-game console."""
        self.send("goal.new", {"title": title, "prompt": prompt or title})

    def answer_decision(self, decision_id: str, option: Optional[str] = None, text: Optional[str] = None) -> None:
        """Submit a human decision from the in-game Decision Podium."""
        self.send("decision.answer", {"decision_id": decision_id, "option": option, "text": text})

    def trigger_action(self, object_id: str, action_id: str, params: Optional[Dict[str, Any]] = None) -> None:
        """Trigger interactive terminal action."""
        self.send("interactive.action", {
            "object_id": object_id,
            "action_id": action_id,
            "params": params or {},
        })


voxel_net_client = VoxelNetworkClient()
