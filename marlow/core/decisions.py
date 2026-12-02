"""Human-in-the-loop decision system for Marlow AI."""

import time
from typing import Dict, List, Optional
from marlow.core.bus import global_bus
from marlow.server.protocol import (
    Decision,
    DecisionAnswer,
    DecisionKind,
    DecisionStatus,
)


class DecisionError(Exception):
    """Raised on invalid decision operations."""
    pass


class DecisionManager:
    """Manages user-facing decisions (questions, permissions, merge approvals)."""

    def __init__(self) -> None:
        self._decisions: Dict[str, Decision] = {}
        self._counter: int = 1

    def list_decisions(self) -> List[Decision]:
        """Return all decisions."""
        return list(self._decisions.values())

    def get_decision(self, decision_id: str) -> Optional[Decision]:
        """Get decision by ID."""
        return self._decisions.get(decision_id)

    def get_open_decisions(self) -> List[Decision]:
        """Get open decisions waiting for response, ordered oldest first."""
        open_list = [d for d in self._decisions.values() if d.status == DecisionStatus.OPEN]
        open_list.sort(key=lambda d: d.created_at)
        return open_list

    def create_decision(
        self,
        agent_id: str,
        kind: DecisionKind,
        question: str,
        options: Optional[List[str]] = None,
        context: Optional[str] = None,
        task_id: Optional[str] = None,
        repo_id: Optional[str] = None,
        worktree: Optional[str] = None,
        tool: Optional[str] = None,
    ) -> Decision:
        """Create and broadcast a new decision request."""
        decision_id = f"d{self._counter}"
        self._counter += 1

        decision = Decision(
            id=decision_id,
            agent_id=agent_id,
            kind=kind,
            question=question,
            options=options or (["Allow once", "Always allow", "Deny"] if kind == DecisionKind.PERMISSION else ["Merge", "Request changes", "Reject"] if kind == DecisionKind.MERGE else []),
            context=context,
            status=DecisionStatus.OPEN,
            task_id=task_id,
            repo_id=repo_id,
            worktree=worktree,
            tool=tool,
            created_at=int(time.time() * 1000),
        )

        self._decisions[decision_id] = decision
        self._emit_update("decision.created", decision)
        return decision

    def answer_decision(
        self,
        decision_id: str,
        option: Optional[str] = None,
        text: Optional[str] = None,
    ) -> Decision:
        """Answer an open decision."""
        decision = self.get_decision(decision_id)
        if not decision:
            raise DecisionError(f"Decision '{decision_id}' not found.")
        if decision.status != DecisionStatus.OPEN:
            raise DecisionError(f"Decision '{decision_id}' is already {decision.status}.")

        decision.status = DecisionStatus.ANSWERED
        decision.answer = DecisionAnswer(
            option=option,
            text=text,
            ts=int(time.time() * 1000)
        )

        self._emit_update("decision.answered", decision)
        return decision

    def cancel_decision(self, decision_id: str) -> Decision:
        """Cancel an open decision."""
        decision = self.get_decision(decision_id)
        if not decision:
            raise DecisionError(f"Decision '{decision_id}' not found.")
        decision.status = DecisionStatus.CANCELLED
        self._emit_update("decision.cancelled", decision)
        return decision

    def _emit_update(self, event_name: str, decision: Decision) -> None:
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if loop.is_running():
                payload = {"decision": decision.model_dump()}
                asyncio.create_task(global_bus.emit(event_name, payload))
                asyncio.create_task(global_bus.emit("decision.upsert", payload))
                if event_name == "decision.created":
                    asyncio.create_task(global_bus.emit("decision_requested", payload))
        except RuntimeError:
            pass


decision_manager = DecisionManager()
