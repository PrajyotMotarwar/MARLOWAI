"""Asynchronous event bus for Marlow AI."""

import asyncio
from typing import Any, Callable, Coroutine, Dict, List, Set


EventHandler = Callable[[Dict[str, Any]], Coroutine[Any, Any, None]]


class EventBus:
    """Pub/Sub event bus supporting typed channels and wildcard listeners."""

    def __init__(self) -> None:
        self._subscribers: Dict[str, Set[EventHandler]] = {}
        self._all_subscribers: Set[EventHandler] = set()

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """Subscribe a handler function to a specific event type, or '*' for all events."""
        if event_type == "*":
            self._all_subscribers.add(handler)
        else:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = set()
            self._subscribers[event_type].add(handler)

    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        """Unsubscribe a handler function."""
        if event_type == "*":
            self._all_subscribers.discard(handler)
        elif event_type in self._subscribers:
            self._subscribers[event_type].discard(handler)

    async def emit(self, event_type: str, payload: Dict[str, Any]) -> None:
        """Publish an event to all subscribed handlers concurrently."""
        event_data = {"type": event_type, **payload}
        handlers: List[EventHandler] = list(self._all_subscribers)
        if event_type in self._subscribers:
            handlers.extend(list(self._subscribers[event_type]))

        if not handlers:
            return

        tasks = [asyncio.create_task(self._safe_call(h, event_data)) for h in handlers]
        await asyncio.gather(*tasks, return_exceptions=True)

    async def _safe_call(self, handler: EventHandler, data: Dict[str, Any]) -> None:
        try:
            await handler(data)
        except Exception as e:
            # Prevent single subscriber failure from crashing event loop
            print(f"[EventBus Error] Exception in handler {handler}: {e}")


global_bus = EventBus()
