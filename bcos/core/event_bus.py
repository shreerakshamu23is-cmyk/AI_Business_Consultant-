"""
BCOS Event Bus
==============
Lightweight in-memory pub/sub system.
Every module communicates through here — nothing calls modules directly.
"""

import logging
from collections import defaultdict
from typing import Callable, Dict, List

logger = logging.getLogger("bcos.event_bus")


class EventBus:
    """
    Simple synchronous event bus.
    Modules subscribe to event names and are called when events are emitted.
    """

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._history: List[dict] = []

    def subscribe(self, event_name: str, handler: Callable):
        """Register a handler for an event type."""
        self._subscribers[event_name].append(handler)
        logger.debug("[EventBus] Subscribed: %s → %s", event_name, handler.__name__)

    def emit(self, event_name: str, payload: dict = None):
        """
        Fire an event. All registered handlers are called synchronously.
        payload is passed as a dict to each handler.
        """
        payload = payload or {}
        payload["_event"] = event_name
        self._history.append(payload)

        handlers = self._subscribers.get(event_name, [])
        logger.debug("[EventBus] Emit: %s → %d handlers", event_name, len(handlers))

        for handler in handlers:
            try:
                handler(payload)
            except Exception as e:
                logger.error(
                    "[EventBus] Handler %s failed for event %s: %s",
                    handler.__name__, event_name, e
                )

    def get_history(self, event_name: str = None) -> list:
        """Return all emitted events, optionally filtered by name."""
        if event_name:
            return [e for e in self._history if e.get("_event") == event_name]
        return self._history.copy()

    def clear_history(self):
        self._history.clear()


# ── Singleton for use across all modules ──────────────────────────────────────
_bus = EventBus()


def get_event_bus() -> EventBus:
    """Return the global singleton event bus."""
    return _bus
