"""
BCOS State Machine
==================
Tracks which cognitive state BCOS is currently in.
Every state transition is logged to the Event Bus.
"""

from enum import Enum
import logging
from bcos.core.event_bus import get_event_bus

logger = logging.getLogger("bcos.state_machine")


class BCOSState(Enum):
    IDLE          = "idle"
    OBSERVING     = "observing"
    HYPOTHESIZING = "hypothesizing"
    COLLECTING    = "collecting"
    FUSING        = "fusing"
    DEBATING      = "debating"
    REFLECTING    = "reflecting"
    GOVERNING     = "governing"
    SYNTHESIZING  = "synthesizing"
    WAITING       = "waiting"       # Human approval needed
    LEARNING      = "learning"
    REPORTING     = "reporting"
    TASK_STUCK    = "task_stuck"    # Monitor detected stuck loop
    TASK_FAILED   = "task_failed"   # Hard failure
    DONE          = "done"


class BCOSStateMachine:
    def __init__(self):
        self.state      = BCOSState.IDLE
        self._history   = []
        self._bus       = get_event_bus()

    def transition(self, new_state: BCOSState, cycle_id: str = ""):
        old = self.state
        self.state = new_state
        entry = {"from": old.value, "to": new_state.value, "cycle_id": cycle_id}
        self._history.append(entry)
        logger.info("[StateMachine] %s → %s", old.value, new_state.value)
        self._bus.emit("STATE_CHANGE", entry)

    def current(self) -> str:
        return self.state.value

    def is_running(self) -> bool:
        return self.state not in (
            BCOSState.IDLE, BCOSState.DONE,
            BCOSState.TASK_STUCK, BCOSState.TASK_FAILED
        )

    def get_history(self) -> list:
        return self._history.copy()

    def reset(self):
        self.state = BCOSState.IDLE
        self._history.clear()
