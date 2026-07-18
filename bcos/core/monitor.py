"""
BCOS Task Monitor Agent
=======================
File:    core/monitor.py
Purpose: Subscribes to the BCOS Event Bus and monitors the health of every
         cognitive cycle. Detects stuck loops, governance overloads, scheduler
         misses, parse failures, goal stalls, and operating mode drift.
         Emits typed recovery events back into the Event Bus.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import datetime
import logging

logger = logging.getLogger("bcos.monitor")


class MonitorEvent:
    CYCLE_START         = "CYCLE_START"
    TASK_COMPLETED      = "TASK_COMPLETED"
    TASK_STUCK          = "TASK_STUCK"
    TASK_FAILED         = "TASK_FAILED"
    TASK_RECOVERED      = "TASK_RECOVERED"
    LOOP_OVERRUN        = "LOOP_OVERRUN"
    SCHEDULER_MISS      = "SCHEDULER_MISS"
    GOVERNANCE_OVERLOAD = "GOVERNANCE_OVERLOAD"
    GOAL_STALL          = "GOAL_STALL"
    MODE_DRIFT          = "MODE_DRIFT"


@dataclass
class CycleHealth:
    cycle_id: str
    loop_count: int = 0
    confidence_history: List[float] = field(default_factory=list)
    governance_fail_count: int = 0
    parse_fail_count: int = 0
    started_at: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat())
    status: str = "running"

    def latest_confidence(self) -> Optional[float]:
        return self.confidence_history[-1] if self.confidence_history else None

    def confidence_delta(self) -> float:
        if len(self.confidence_history) < 2:
            return 0.0
        return self.confidence_history[-1] - self.confidence_history[-2]

    def is_stalling(self, min_gain: float) -> bool:
        return self.confidence_delta() < min_gain

    def is_confidence_anomaly(self, z_threshold: float = 2.0) -> bool:
        """v1.5: Statistical Z-Score anomaly detection."""
        if len(self.confidence_history) < 3:
            return False
        import statistics
        try:
            mean = statistics.mean(self.confidence_history[:-1])
            stdev = statistics.stdev(self.confidence_history[:-1])
            if stdev == 0:
                return False
            z_score = abs(self.confidence_history[-1] - mean) / stdev
            return z_score > z_threshold
        except Exception:
            return False

    def to_dict(self) -> dict:
        return {
            "cycle_id":              self.cycle_id,
            "loop_count":            self.loop_count,
            "confidence_history":    self.confidence_history,
            "governance_fail_count": self.governance_fail_count,
            "parse_fail_count":      self.parse_fail_count,
            "started_at":            self.started_at,
            "status":                self.status,
        }


class TaskMonitorAgent:
    MAX_LOOP_COUNT      = 5
    MAX_ABS_LOOP_COUNT  = 10
    MIN_CONFIDENCE_GAIN = 2.0
    MAX_GOV_FAILS       = 3
    MAX_PARSE_FAILS     = 3
    EMERGENCY_MODE_DAYS = 30
    GOAL_STALL_WEEKS    = 4
    GOAL_STALL_THRESHOLD= 0.5
    SCHEDULER_GRACE_MIN = 30

    def __init__(self, event_bus, decision_memory=None):
        self.event_bus       = event_bus
        self.decision_memory = decision_memory
        self.cycles: Dict[str, CycleHealth] = {}
        self._subscribe()
        logger.info("[TaskMonitor] Initialised. Subscribed to Event Bus.")

    def _subscribe(self):
        subscriptions = {
            "LOOP_TICK":             self._on_loop_tick,
            "CONFIDENCE_UPDATE":     self._on_confidence_update,
            "GOVERNANCE_FAIL":       self._on_governance_fail,
            "GEMMA_PARSE_FAIL":      self._on_parse_fail,
            "CYCLE_COMPLETE":        self._on_cycle_complete,
            "CYCLE_RETRY":           self._on_cycle_retry,
            "SCHEDULER_FIRED":       self._on_scheduler_fired,
            "GOAL_GAP_UPDATE":       self._on_goal_gap_update,
            "OPERATING_MODE_UPDATE": self._on_mode_update,
        }
        for event_name, handler in subscriptions.items():
            self.event_bus.subscribe(event_name, handler)

    def _get_health(self, cycle_id: str) -> CycleHealth:
        return self.cycles.setdefault(cycle_id, CycleHealth(cycle_id=cycle_id))

    def _emit(self, event_type: str, payload: dict):
        payload["emitted_by"] = "TaskMonitorAgent"
        payload["emitted_at"] = datetime.datetime.utcnow().isoformat()
        self.event_bus.emit(event_type, payload)
        logger.warning(f"[TaskMonitor] {event_type} → {payload}")
        if self.decision_memory:
            self.decision_memory.log_monitor_event(event_type, payload)

    def _minutes_late(self, scheduled_iso: str, actual_iso: str) -> float:
        try:
            s = datetime.datetime.fromisoformat(scheduled_iso)
            a = datetime.datetime.fromisoformat(actual_iso)
            return max((a - s).total_seconds() / 60.0, 0.0)
        except Exception:
            return 0.0

    def _on_loop_tick(self, event: dict):
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.loop_count += 1

        if health.loop_count > self.MAX_ABS_LOOP_COUNT:
            health.status = "failed"
            self._emit(MonitorEvent.LOOP_OVERRUN, {
                "cycle_id":   cid,
                "loop_count": health.loop_count,
                "reason":     "Absolute loop limit exceeded",
                "action":     "force_stop_save_workspace",
            })
            return

        if health.loop_count > self.MAX_LOOP_COUNT:
            if health.is_stalling(self.MIN_CONFIDENCE_GAIN):
                health.status = "stuck"
                self._emit(MonitorEvent.TASK_STUCK, {
                    "cycle_id":           cid,
                    "loop_count":         health.loop_count,
                    "confidence_history": health.confidence_history,
                    "confidence_delta":   health.confidence_delta(),
                    "reason":             "No sufficient confidence gain after max loop cycles",
                    "action":             "pause_and_alert_owner",
                })
            elif health.is_confidence_anomaly():
                health.status = "stuck"
                self._emit(MonitorEvent.TASK_STUCK, {
                    "cycle_id":           cid,
                    "loop_count":         health.loop_count,
                    "confidence_history": health.confidence_history,
                    "reason":             "Statistical Z-score anomaly detected in confidence updates",
                    "action":             "pause_and_alert_owner",
                })

    def _on_confidence_update(self, event: dict):
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        score  = float(event.get("confidence", 0))
        health.confidence_history.append(score)

    def _on_governance_fail(self, event: dict):
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.governance_fail_count += 1
        if health.governance_fail_count > self.MAX_GOV_FAILS:
            self._emit(MonitorEvent.GOVERNANCE_OVERLOAD, {
                "cycle_id":   cid,
                "fail_count": health.governance_fail_count,
                "reasons":    event.get("accumulated_reasons", []),
                "action":     "escalate_to_human_approval_gate",
            })

    def _on_parse_fail(self, event: dict):
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.parse_fail_count += 1
        if health.parse_fail_count > self.MAX_PARSE_FAILS:
            health.status = "failed"
            self._emit(MonitorEvent.TASK_FAILED, {
                "cycle_id":   cid,
                "fail_count": health.parse_fail_count,
                "reason":     "Gemma JSON parse failures exceeded threshold",
                "action":     "switch_to_offline_fallback_mode",
            })

    def _on_cycle_complete(self, event: dict):
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.status = "completed"
        self._emit(MonitorEvent.TASK_COMPLETED, {
            "cycle_id":           cid,
            "confidence":         event.get("confidence"),
            "loops_taken":        health.loop_count,
            "governance_fails":   health.governance_fail_count,
            "parse_fails":        health.parse_fail_count,
            "confidence_history": health.confidence_history,
        })

    def _on_cycle_retry(self, event: dict):
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        if health.status == "stuck":
            health.status = "recovered"
            self._emit(MonitorEvent.TASK_RECOVERED, {
                "cycle_id":    cid,
                "loops_taken": health.loop_count,
                "reason":      "Retry after TASK_STUCK succeeded",
            })

    def _on_scheduler_fired(self, event: dict):
        scheduled = event.get("scheduled_at", "")
        actual    = datetime.datetime.utcnow().isoformat()
        job_name  = event.get("job_name", "unknown_job")
        late_min  = self._minutes_late(scheduled, actual)
        if late_min > self.SCHEDULER_GRACE_MIN:
            self._emit(MonitorEvent.SCHEDULER_MISS, {
                "job_name":     job_name,
                "scheduled_at": scheduled,
                "actual_at":    actual,
                "minutes_late": round(late_min, 1),
                "action":       "re_trigger_immediately",
            })

    def _on_goal_gap_update(self, event: dict):
        gap_history: list = event.get("gap_history", [])
        if len(gap_history) < self.GOAL_STALL_WEEKS:
            return
        recent  = gap_history[-self.GOAL_STALL_WEEKS:]
        movement = max(recent) - min(recent)
        if movement < self.GOAL_STALL_THRESHOLD:
            self._emit(MonitorEvent.GOAL_STALL, {
                "gap_history":  recent,
                "movement_pct": round(movement, 2),
                "weeks_checked": self.GOAL_STALL_WEEKS,
                "action":       "trigger_goal_validity_engine",
            })

    def _on_mode_update(self, event: dict):
        mode          = event.get("mode", "")
        days_in_mode  = event.get("days_in_mode", 0)
        if mode == "Emergency" and days_in_mode > self.EMERGENCY_MODE_DAYS:
            self._emit(MonitorEvent.MODE_DRIFT, {
                "mode":         mode,
                "days_in_mode": days_in_mode,
                "action":       "surface_to_owner_with_full_context",
                "message":      (
                    f"BCOS has been in Emergency mode for {days_in_mode} days. "
                    "The business situation may have changed structurally. "
                    "Owner review is required to continue."
                ),
            })

    def get_cycle_status(self, cycle_id: str) -> dict:
        health = self.cycles.get(cycle_id)
        return health.to_dict() if health else {"cycle_id": cycle_id, "status": "not_found"}

    def get_all_cycles(self) -> List[dict]:
        return [h.to_dict() for h in self.cycles.values()]

    def reset_cycle(self, cycle_id: str):
        self.cycles.pop(cycle_id, None)
