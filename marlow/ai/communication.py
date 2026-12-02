"""Real-time agent-to-agent communication and structured handoff system for Marlow AI."""

import time
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from marlow.core.bus import global_bus


class MessageType(str, Enum):
    HANDOVER = "handover"
    QUERY = "query"
    RESPONSE = "response"
    ALERT = "alert"
    REVIEW_REQUEST = "review_request"
    REVIEW_FEEDBACK = "review_feedback"
    STATUS_UPDATE = "status_update"
    BUG_REPORT = "bug_report"
    ESCALATION = "escalation"
    APPROVAL_REQUEST = "approval_request"
    ANNOUNCEMENT = "announcement"
    USER_DIRECT = "user_direct"


class AgentMessage(BaseModel):
    id: str
    sender_id: str
    recipient_id: str  # specific agent id, "dept:<name>", or "all"
    task_id: Optional[str] = None
    message_type: MessageType = MessageType.STATUS_UPDATE
    content: str
    artifacts: List[str] = Field(default_factory=list)
    timestamp: int = Field(default_factory=lambda: int(time.time() * 1000))


class CommunicationHub:
    """Manages agent-to-agent messages, broadcast channels, and handoffs."""

    def __init__(self) -> None:
        self.messages: List[AgentMessage] = []
        self._counter: int = 1

    def send_message(
        self,
        sender_id: str,
        recipient_id: str,
        content: str,
        message_type: MessageType = MessageType.STATUS_UPDATE,
        task_id: Optional[str] = None,
        artifacts: Optional[List[str]] = None,
    ) -> AgentMessage:
        """Deliver a message between agents and broadcast event to bus."""
        msg_id = f"msg_{self._counter}"
        self._counter += 1

        msg = AgentMessage(
            id=msg_id,
            sender_id=sender_id.lower(),
            recipient_id=recipient_id.lower(),
            task_id=task_id,
            message_type=message_type,
            content=content,
            artifacts=artifacts or [],
            timestamp=int(time.time() * 1000),
        )

        self.messages.append(msg)
        if len(self.messages) > 1000:
            self.messages.pop(0)

        # Broadcast event asynchronously so Minecraft HQ speech bubbles and UI pick it up
        self._emit_message(msg)
        return msg

    def get_messages_for_agent(self, agent_id: str) -> List[AgentMessage]:
        """Fetch all messages sent directly to this agent, or to 'all'."""
        aid = agent_id.lower()
        return [
            m for m in self.messages
            if m.recipient_id in (aid, "all") or m.sender_id == aid
        ]

    def get_conversation_between(self, agent_a: str, agent_b: str) -> List[AgentMessage]:
        """Fetch direct conversation thread between two agents."""
        a, b = agent_a.lower(), agent_b.lower()
        return [
            m for m in self.messages
            if (m.sender_id == a and m.recipient_id == b) or (m.sender_id == b and m.recipient_id == a)
        ]

    def get_task_handoffs(self, task_id: str) -> List[AgentMessage]:
        """Retrieve all handover messages associated with a task."""
        return [
            m for m in self.messages
            if m.task_id == task_id and m.message_type == MessageType.HANDOVER
        ]

    def _emit_message(self, msg: AgentMessage) -> None:
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(
                    global_bus.emit("agent.message", {"message": msg.model_dump()})
                )
        except RuntimeError:
            pass


comm_hub = CommunicationHub()
