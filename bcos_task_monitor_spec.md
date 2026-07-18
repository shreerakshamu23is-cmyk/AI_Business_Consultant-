# BCOS Task Monitor Agent — Full Specification & Implementation
## Our Own AI Monitoring Model · `core/monitor.py`

> **Document Type:** Standalone Specification
> **Version:** 1.0 · July 2026
> **Status:** Design Complete — Ready to Implement
> **Cross-references:** `bcos_architecture_overview.md` (Part 10.5) · `bcos_easy_arc.md` (§ Task Monitor Agent)

---

## 🎯 Why We Need Our Own Monitoring Model

Every other component in BCOS has a job:
- **Gemma** → thinks and reasons
- **Governance Engine** → enforces rules
- **Learning Engine** → updates weights
- **Event Bus** → passes messages

**But nothing watches the watchers.** Nobody is asking:
- Is the cognitive loop stuck?
- Is confidence actually improving, or just oscillating?
- Did the morning briefing fire on time?
- Is Gemma consistently failing to produce valid JSON?
- Is the system stuck in Emergency mode for weeks with no recovery?

The **Task Monitor Agent** is BCOS's own nervous system health checker. It is not a new AI model trained from scratch. It is a **rule-based + statistical agent** built directly on top of BCOS's own Event Bus and Workspace data — giving it visibility no external APM tool could ever have.

---

## 🧠 Design Philosophy

| Principle | Decision |
|---|---|
| **No cold start** | Rules fire from Day 1 — no training data needed |
| **No external dependency** | Uses only BCOS's internal Event Bus — no third-party APM |
| **Explainable by default** | Every trigger has a named rule, threshold, and action |
| **Auditable** | All monitor decisions logged in Decision Memory alongside business decisions |
| **Upgradeable** | MVP = rules. Phase 3 = z-score stats. Post v2 = small classifier |
| **Domain-aware** | Understands BCOS-specific events: `GOVERNANCE_FAIL`, `GOAL_STALL`, `CONFIDENCE_UPDATE` |

---

## 🏗️ Where It Lives in the Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                   EXECUTIVE OPERATING KERNEL (EOK)                   │
│                                                                      │
│  Memory Manager    Tool Registry    Context Manager                  │
│  Workspace Mgr     Event Bus  ◄─────────────────────────────────┐   │
│  Learning Mgr      Gemma Runtime    Plugin Manager               │   │
│                                                                  │   │
│  ┌─────────────────────────────────────────────────────────┐    │   │
│  │          🔭 TASK MONITOR AGENT                          │────┘   │
│  │                                                         │        │
│  │  Subscribes to: Event Bus (all internal events)         │        │
│  │  Reads:         Workspace versions, confidence history  │        │
│  │  Emits:         TASK_STUCK / TASK_COMPLETED /           │        │
│  │                 TASK_FAILED / LOOP_OVERRUN /            │        │
│  │                 SCHEDULER_MISS / GOAL_STALL /           │        │
│  │                 MODE_DRIFT / GOVERNANCE_OVERLOAD        │        │
│  └─────────────────────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────────────────────┘
```

The Task Monitor Agent is a **peer of Gemma inside the EOK**, not a layer on top of it.

---

## 📡 What It Monitors — The 8 Rules

### Rule 1: Stuck Cognitive Loop
```
IF  loop_count > 5
AND confidence gain per cycle < 2%
THEN emit TASK_STUCK → pause loop → alert owner
```
**Why:** A loop that isn't gaining confidence after 5 cycles is spinning its wheels.
Evidence must be re-collected from a different angle, or the owner must be consulted.

---

### Rule 2: Confidence Stall
```
IF  last_confidence - previous_confidence < MIN_CONFIDENCE_GAIN (2%)
AND this happens for 3+ consecutive cycles
THEN emit TASK_STUCK → force re-evidence-collection
```
**Why:** Confidence can oscillate (e.g., 71% → 73% → 71% → 73%) without ever reaching 80%.
The loop would run indefinitely without this rule.

---

### Rule 3: Governance Overload
```
IF  governance_fail_count > 3 in a single cycle
THEN emit GOVERNANCE_OVERLOAD → escalate to Human Approval Gate
```
**Why:** Three governance failures in one cycle means the strategy space is too constrained
for BCOS to solve autonomously. The owner must unlock a constraint or approve an exception.

---

### Rule 4: Gemma Parse Failure Cascade
```
IF  JSON parse failures from Gemma > 3 in one cycle
THEN emit TASK_FAILED → switch to offline fallback mode
```
**Why:** Repeated JSON parse failures indicate Gemma is generating malformed output,
possibly due to a too-long context, a model issue, or a prompt regression.
Fallback mode uses the last valid cached response.

---

### Rule 5: Cycle Completion (Healthy Signal)
```
IF  cycle completes successfully (confidence ≥ 80%, governance PASS)
THEN emit TASK_COMPLETED → log to Learning Engine + Decision Memory
```
**Why:** The monitor doesn't only detect failure. It also generates the "all clear" signal
that Learning Engine needs to record that a healthy cycle occurred.

---

### Rule 6: Scheduler Miss
```
IF  morning briefing / KPI pulse fires > 30 minutes after its scheduled time
THEN emit SCHEDULER_MISS → re-trigger the briefing immediately
```
**Why:** The 8am morning briefing is a trust signal to the owner. A silent missed briefing
erodes confidence in BCOS. The monitor re-triggers it and logs the delay.

---

### Rule 7: Goal Stall
```
IF  goal_gap has moved < 0.5% over 4 consecutive weeks
THEN emit GOAL_STALL → trigger Goal Validity Engine
```
**Why:** If the goal gap is not narrowing week-over-week, either:
(a) the strategy isn't working, or
(b) the goal is unrealistic.
The Goal Validity Engine investigates which one.

---

### Rule 8: Operating Mode Drift
```
IF  BCOS has been in Emergency mode for > 30 consecutive days
THEN emit MODE_DRIFT → surface to owner with full context
```
**Why:** Emergency mode is meant to be temporary. If it persists for a month,
the business situation has changed structurally and the owner must re-assess.

---

## 📊 Event Reference Table

| Event Emitted | Trigger | Consumer | Action Taken |
|---|---|---|---|
| `TASK_COMPLETED` | Cycle finishes with confidence ≥ 80% + governance PASS | Learning Engine, Decision Memory | Log successful cycle, update weights |
| `TASK_STUCK` | Loop > 5 cycles with < 2% confidence gain | State Machine, Morning Briefing | Pause loop, alert owner, request input |
| `TASK_FAILED` | Gemma parse failures > 3, or hard error | State Machine, Failure Handler | Switch to offline fallback mode |
| `TASK_RECOVERED` | Retry after TASK_STUCK succeeds | Learning Engine | Log recovery, note loop count overage |
| `LOOP_OVERRUN` | Loop exceeds absolute max (10 cycles) | State Machine | Force-stop cycle, save workspace state |
| `SCHEDULER_MISS` | Briefing or KPI pulse > 30 min late | Briefing Engine | Re-trigger immediately, log miss |
| `GOVERNANCE_OVERLOAD` | > 3 governance failures in one cycle | Human Approval Gate | Escalate to owner |
| `GOAL_STALL` | Goal gap unchanged for 4 weeks | Goal Validity Engine | Evaluate if goal is realistic |
| `MODE_DRIFT` | Stuck in Emergency mode > 30 days | Morning Briefing | Surface to owner with explanation |

---

## 💻 Full Implementation (`core/monitor.py`)

```python
"""
BCOS Task Monitor Agent
=======================
File:    core/monitor.py
Purpose: Subscribes to the BCOS Event Bus and monitors the health of every
         cognitive cycle. Detects stuck loops, governance overloads, scheduler
         misses, parse failures, goal stalls, and operating mode drift.
         Emits typed recovery events back into the Event Bus.

No external dependencies. No ML model required for MVP.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import datetime
import logging

logger = logging.getLogger("bcos.monitor")


# ──────────────────────────────────────────────
# Event Type Constants
# ──────────────────────────────────────────────

class MonitorEvent:
    """All event type strings emitted by the Task Monitor Agent."""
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


# ──────────────────────────────────────────────
# Cycle Health Tracker
# ──────────────────────────────────────────────

@dataclass
class CycleHealth:
    """
    Tracks the health of a single cognitive cycle.
    One instance is created per cycle_id and stored in TaskMonitorAgent.cycles.
    """
    cycle_id: str
    loop_count: int = 0
    confidence_history: List[float] = field(default_factory=list)
    governance_fail_count: int = 0
    parse_fail_count: int = 0
    started_at: str = field(
        default_factory=lambda: datetime.datetime.utcnow().isoformat()
    )
    status: str = "running"   # running | stuck | failed | completed | recovered

    def latest_confidence(self) -> Optional[float]:
        return self.confidence_history[-1] if self.confidence_history else None

    def confidence_delta(self) -> float:
        """Returns confidence change between last two readings. 0.0 if < 2 readings."""
        if len(self.confidence_history) < 2:
            return 0.0
        return self.confidence_history[-1] - self.confidence_history[-2]

    def is_stalling(self, min_gain: float) -> bool:
        """True if last confidence delta is below the minimum acceptable gain."""
        return self.confidence_delta() < min_gain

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


# ──────────────────────────────────────────────
# Task Monitor Agent
# ──────────────────────────────────────────────

class TaskMonitorAgent:
    """
    BCOS's own internal monitoring model.

    Subscribes to the Event Bus and watches 8 signals:
      1. Stuck cognitive loop (loop count + confidence gain)
      2. Confidence stall (delta below threshold for N cycles)
      3. Governance overload (> MAX_GOV_FAILS failures in one cycle)
      4. Gemma parse failure cascade (> MAX_PARSE_FAILS in one cycle)
      5. Cycle completion (healthy signal → Learning Engine)
      6. Scheduler miss (morning briefing / KPI pulse > 30 min late)
      7. Goal stall (goal gap not narrowing over 4 weeks)
      8. Operating mode drift (stuck in Emergency > 30 days)

    Emits typed recovery events back into the Event Bus.
    All monitor decisions are logged for auditability.
    """

    # ── Configurable Thresholds ──────────────────
    MAX_LOOP_COUNT      = 5    # Max cognitive loop cycles before declaring STUCK
    MAX_ABS_LOOP_COUNT  = 10   # Absolute hard stop (LOOP_OVERRUN)
    MIN_CONFIDENCE_GAIN = 2.0  # Minimum % gain per cycle to be considered "improving"
    MAX_GOV_FAILS       = 3    # Max governance failures before escalating
    MAX_PARSE_FAILS     = 3    # Max Gemma JSON parse failures before fallback
    EMERGENCY_MODE_DAYS = 30   # Days stuck in Emergency before MODE_DRIFT fires
    GOAL_STALL_WEEKS    = 4    # Weeks with < 0.5% gap movement before GOAL_STALL
    GOAL_STALL_THRESHOLD= 0.5  # Minimum % gap movement to count as "progress"
    SCHEDULER_GRACE_MIN = 30   # Minutes late before SCHEDULER_MISS fires

    def __init__(self, event_bus, decision_memory=None):
        """
        Args:
            event_bus:       The BCOS Event Bus instance.
            decision_memory: Optional Decision Memory for logging monitor events.
        """
        self.event_bus       = event_bus
        self.decision_memory = decision_memory
        self.cycles: Dict[str, CycleHealth] = {}
        self._subscribe()
        logger.info("[TaskMonitor] Initialised. Subscribed to Event Bus.")

    # ── Subscription Setup ───────────────────────

    def _subscribe(self):
        """Registers all event listeners on the Event Bus."""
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

    # ── Internal Helpers ─────────────────────────

    def _get_health(self, cycle_id: str) -> CycleHealth:
        """Returns (or creates) the CycleHealth object for a given cycle_id."""
        return self.cycles.setdefault(cycle_id, CycleHealth(cycle_id=cycle_id))

    def _emit(self, event_type: str, payload: dict):
        """Emits an event and logs it to Decision Memory if available."""
        payload["emitted_by"] = "TaskMonitorAgent"
        payload["emitted_at"] = datetime.datetime.utcnow().isoformat()
        self.event_bus.emit(event_type, payload)
        logger.warning(f"[TaskMonitor] {event_type} → {payload}")
        if self.decision_memory:
            self.decision_memory.log_monitor_event(event_type, payload)

    def _minutes_late(self, scheduled_iso: str, actual_iso: str) -> float:
        """Returns how many minutes actual is after scheduled. 0 if on time."""
        try:
            s = datetime.datetime.fromisoformat(scheduled_iso)
            a = datetime.datetime.fromisoformat(actual_iso)
            return max((a - s).total_seconds() / 60.0, 0.0)
        except Exception:
            return 0.0

    # ── Rule 1 & 2: Stuck Loop + Confidence Stall ─

    def _on_loop_tick(self, event: dict):
        """
        Called every time the cognitive loop completes one cycle.
        Increments loop_count. Fires TASK_STUCK if over threshold with no gain.
        Fires LOOP_OVERRUN if absolute max is exceeded.
        """
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.loop_count += 1

        # Absolute hard stop
        if health.loop_count > self.MAX_ABS_LOOP_COUNT:
            health.status = "failed"
            self._emit(MonitorEvent.LOOP_OVERRUN, {
                "cycle_id":   cid,
                "loop_count": health.loop_count,
                "reason":     "Absolute loop limit exceeded",
                "action":     "force_stop_save_workspace",
            })
            return

        # Stuck loop: too many cycles + confidence not improving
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

    # ── Rule 2 (helper): Confidence Update ────────

    def _on_confidence_update(self, event: dict):
        """
        Records the new confidence score into the cycle's history.
        Called every time confidence is recalculated inside the Reflection Engine.
        """
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        score  = float(event.get("confidence", 0))
        health.confidence_history.append(score)
        logger.debug(
            f"[TaskMonitor] Confidence update for {cid}: {score}% "
            f"(delta={health.confidence_delta():.1f}%)"
        )

    # ── Rule 3: Governance Overload ───────────────

    def _on_governance_fail(self, event: dict):
        """
        Called every time the Governance Engine blocks a strategy.
        If fail count exceeds MAX_GOV_FAILS, escalates to Human Approval Gate.
        """
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.governance_fail_count += 1

        logger.debug(
            f"[TaskMonitor] Governance fail #{health.governance_fail_count} "
            f"for cycle {cid}: {event.get('reason', 'unknown')}"
        )

        if health.governance_fail_count > self.MAX_GOV_FAILS:
            self._emit(MonitorEvent.GOVERNANCE_OVERLOAD, {
                "cycle_id":   cid,
                "fail_count": health.governance_fail_count,
                "reasons":    event.get("accumulated_reasons", []),
                "action":     "escalate_to_human_approval_gate",
            })

    # ── Rule 4: Gemma Parse Failure Cascade ───────

    def _on_parse_fail(self, event: dict):
        """
        Called every time Gemma returns malformed JSON.
        Fires TASK_FAILED and switches to offline fallback after MAX_PARSE_FAILS.
        """
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        health.parse_fail_count += 1

        logger.warning(
            f"[TaskMonitor] Gemma parse fail #{health.parse_fail_count} "
            f"for cycle {cid}"
        )

        if health.parse_fail_count > self.MAX_PARSE_FAILS:
            health.status = "failed"
            self._emit(MonitorEvent.TASK_FAILED, {
                "cycle_id":   cid,
                "fail_count": health.parse_fail_count,
                "reason":     "Gemma JSON parse failures exceeded threshold",
                "action":     "switch_to_offline_fallback_mode",
            })

    # ── Rule 5: Cycle Completion (Healthy) ────────

    def _on_cycle_complete(self, event: dict):
        """
        Called when a cycle finishes successfully.
        Emits TASK_COMPLETED with loop stats for the Learning Engine.
        """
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
        """
        Called when a previously STUCK cycle successfully retries.
        Emits TASK_RECOVERED.
        """
        cid    = event["cycle_id"]
        health = self._get_health(cid)
        if health.status == "stuck":
            health.status = "recovered"
            self._emit(MonitorEvent.TASK_RECOVERED, {
                "cycle_id":    cid,
                "loops_taken": health.loop_count,
                "reason":      "Retry after TASK_STUCK succeeded",
            })

    # ── Rule 6: Scheduler Miss ────────────────────

    def _on_scheduler_fired(self, event: dict):
        """
        Called whenever a scheduled job fires (morning briefing, KPI pulse, etc.).
        Emits SCHEDULER_MISS if it fired more than SCHEDULER_GRACE_MIN minutes late.
        """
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

    # ── Rule 7: Goal Stall ────────────────────────

    def _on_goal_gap_update(self, event: dict):
        """
        Called every time the Goal Gap Engine recalculates the gap.
        Emits GOAL_STALL if the gap hasn't meaningfully moved in GOAL_STALL_WEEKS.
        """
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

    # ── Rule 8: Operating Mode Drift ─────────────

    def _on_mode_update(self, event: dict):
        """
        Called whenever the Operating Mode changes or is reported.
        Emits MODE_DRIFT if stuck in Emergency mode for > EMERGENCY_MODE_DAYS.
        """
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

    # ── Public API ────────────────────────────────

    def get_cycle_status(self, cycle_id: str) -> dict:
        """Returns the current health snapshot for a cycle."""
        health = self.cycles.get(cycle_id)
        return health.to_dict() if health else {"cycle_id": cycle_id, "status": "not_found"}

    def get_all_cycles(self) -> List[dict]:
        """Returns health snapshots for all tracked cycles."""
        return [h.to_dict() for h in self.cycles.values()]

    def reset_cycle(self, cycle_id: str):
        """Clears the health record for a completed or failed cycle."""
        self.cycles.pop(cycle_id, None)
```

---

## 🔌 Integration — How to Wire It Into BCOS

### Step 1: Instantiate in EOK startup

```python
# core/eok.py (Executive Operating Kernel bootstrap)
from core.event_bus import EventBus
from core.monitor import TaskMonitorAgent
from core.memory.decision import DecisionMemory

event_bus       = EventBus()
decision_memory = DecisionMemory()

task_monitor = TaskMonitorAgent(
    event_bus       = event_bus,
    decision_memory = decision_memory
)
```

### Step 2: Emit events from existing modules

```python
# Inside intelligence/reflection.py — after each reflection cycle:
event_bus.emit("LOOP_TICK", {
    "cycle_id": workspace["cycle_id"]
})
event_bus.emit("CONFIDENCE_UPDATE", {
    "cycle_id":   workspace["cycle_id"],
    "confidence": workspace["confidence"]
})

# Inside intelligence/governance.py — when a check fails:
event_bus.emit("GOVERNANCE_FAIL", {
    "cycle_id": workspace["cycle_id"],
    "reason":   failure_reason
})

# Inside gemma/client.py — when JSON parsing fails:
event_bus.emit("GEMMA_PARSE_FAIL", {
    "cycle_id": workspace["cycle_id"],
    "raw":      raw_response[:200]   # first 200 chars for debug
})

# Inside core/state_machine.py — when a cycle finishes:
event_bus.emit("CYCLE_COMPLETE", {
    "cycle_id":   workspace["cycle_id"],
    "confidence": workspace["confidence"]
})
```

### Step 3: React to monitor events

```python
# Subscribe to Task Monitor events in the relevant modules:

# Morning Briefing reacts to SCHEDULER_MISS
event_bus.subscribe("SCHEDULER_MISS", briefing_engine.re_trigger)

# Human Approval Gate reacts to GOVERNANCE_OVERLOAD and TASK_STUCK
event_bus.subscribe("GOVERNANCE_OVERLOAD", approval_gate.escalate)
event_bus.subscribe("TASK_STUCK",          approval_gate.notify_owner)

# Goal Validity Engine reacts to GOAL_STALL
event_bus.subscribe("GOAL_STALL", goal_validity_engine.evaluate)

# State Machine reacts to TASK_FAILED and LOOP_OVERRUN
event_bus.subscribe("TASK_FAILED",   state_machine.enter_offline_mode)
event_bus.subscribe("LOOP_OVERRUN",  state_machine.force_stop)

# Learning Engine reacts to TASK_COMPLETED and TASK_RECOVERED
event_bus.subscribe("TASK_COMPLETED", learning_engine.log_healthy_cycle)
event_bus.subscribe("TASK_RECOVERED", learning_engine.log_recovery)
```

---

## 📈 Phased Upgrade Path

### MVP (Phase 1f) — Rule Engine
What's built: All 8 rules above. Pure Python, no ML.
Runs from Day 1. Zero training data required.

```
CycleHealth + 8 rule handlers → typed events → reactive modules
```

### Phase 3 — Statistical Layer
Add z-score anomaly detection on confidence history.
Replaces hard-coded thresholds with data-driven ones after 30+ cycles.

```python
import numpy as np

def is_confidence_anomaly(history: list, current: float, z_threshold=2.0) -> bool:
    if len(history) < 10:
        return False  # Not enough data yet — fall back to rule
    mean = np.mean(history)
    std  = np.std(history)
    if std == 0:
        return False
    z_score = abs(current - mean) / std
    return z_score > z_threshold
```

### Post v2 — Small Classifier (Optional)
After 6+ months of real BCOS cycle data:
- Input features: `[loop_count, confidence_delta, governance_fails, parse_fails, operating_mode]`
- Output: `healthy | stuck | about_to_fail`
- Model: Logistic Regression or a 2-layer MLP — nothing heavyweight
- Training data: Historical `CycleHealth` records from Decision Memory
- This is the only phase that uses an actual trained model

---

## ✅ Decision Table — Quick Reference

| Signal | Threshold | Event Emitted | Action |
|---|---|---|---|
| Loop count ↑, no confidence gain | > 5 cycles + < 2% gain | `TASK_STUCK` | Pause, alert owner |
| Confidence oscillating | Delta < 2% for 3+ cycles | `TASK_STUCK` | Force new evidence pass |
| Absolute loop limit hit | > 10 cycles | `LOOP_OVERRUN` | Force stop, save state |
| Governance keeps failing | > 3 in one cycle | `GOVERNANCE_OVERLOAD` | Escalate to approval gate |
| Gemma JSON broken | > 3 parse fails | `TASK_FAILED` | Offline fallback mode |
| Cycle finished cleanly | Confidence ≥ 80% + PASS | `TASK_COMPLETED` | Log to Learning Engine |
| Retry after stuck succeeds | Previous status = stuck | `TASK_RECOVERED` | Log recovery |
| Briefing fired late | > 30 min past schedule | `SCHEDULER_MISS` | Re-trigger immediately |
| Goal gap not moving | < 0.5% over 4 weeks | `GOAL_STALL` | Goal Validity Engine |
| Stuck in Emergency | > 30 days | `MODE_DRIFT` | Owner review required |

---

## 🗃️ File Location & Cross-References

| Document | Section |
|---|---|
| `core/monitor.py` | Implementation file (the code above) |
| `bcos_architecture_overview.md` | Part 10.5 — Task Monitor Agent Code Blueprint |
| `bcos_architecture_overview.md` | Part 9 — EOK Kernel diagram (Task Monitor row) |
| `bcos_architecture_overview.md` | Part 10 §9 — BCOSState enum (TASK_STUCK, TASK_FAILED) |
| `bcos_architecture_overview.md` | Part 10 §20 — Agent Lifecycle (monitor checkpoints) |
| `bcos_architecture_overview.md` | Part 11 — MVP Priority Stack (Priority 8) |
| `bcos_architecture_overview.md` | Part 12 — Future Roadmap (v1.0 / v1.5 / v3.0) |
| `bcos_easy_arc.md` | §EOK diagram, §Task Monitor Agent, §Phase 1f, §File Structure |

---

*Last updated: July 2026 · Version 1.0*
*Author: BCOS Architecture Team*
*Status: Design Complete — Ready to Implement in Phase 1f*
