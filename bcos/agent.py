"""
BCOS Advisory Agent
===================
The main entry point that runs the full cognitive loop.
Glues together workspace, event bus, and the intelligence pipeline.
"""

import logging
from bcos.core.workspace import create_workspace
from bcos.core.event_bus import get_event_bus
from bcos.core.state_machine import BCOSStateMachine
from bcos.core.monitor import TaskMonitorAgent
from bcos.core.memory.manager import get_memory_manager
from bcos.intelligence.pipeline import (
    run_hypothesis_engine,
    collect_evidence,
    fuse_evidence,
    run_committee_debate,
    run_reflection,
    run_governance,
    run_ceo_synthesis,
    run_learning
)
from bcos.intelligence.safety import (
    check_cash_runway,
    check_goal_validity,
    check_crisis_trajectory,
    run_stress_tests
)

logger = logging.getLogger("bcos.agent")
bus = get_event_bus()

# Initialize monitor and state machine
memory_mgr = get_memory_manager()
monitor = TaskMonitorAgent(event_bus=bus, decision_memory=memory_mgr)
state_machine = BCOSStateMachine()

def execute_advisory_cycle(
    question: str,
    revenue: float,
    expenses: float,
    cash: float,
    target_margin: float,
    business_name: str = "My Business",
    industry: str = "Retail"
) -> dict:
    """
    Run a full cognitive cycle end-to-end.
    Returns the final workspace.
    """
    state_machine.reset()
    bus.clear_history()

    workspace = create_workspace(
        business_name=business_name,
        industry=industry,
        current_revenue=revenue,
        current_expenses=expenses,
        current_cash=cash,
        target_margin=target_margin,
        owner_question=question
    )

    bus.emit("CYCLE_START", {"cycle_id": workspace["cycle_id"]})
    logger.info("[Agent] Starting cycle %s", workspace["cycle_id"])

    try:
        # v1.5 Safety Checks (Start of cycle)
        workspace = check_cash_runway(workspace)
        workspace = check_goal_validity(workspace)
        workspace = check_crisis_trajectory(workspace)

        # Pipeline Steps
        workspace = run_hypothesis_engine(workspace)
        workspace = collect_evidence(workspace)
        workspace = fuse_evidence(workspace)
        workspace = run_committee_debate(workspace)
        workspace = run_reflection(workspace, max_cycles=2)
        workspace = run_governance(workspace)
        
        # v1.5 Stress Testing
        workspace = run_stress_tests(workspace)
        
        workspace = run_ceo_synthesis(workspace)
        
        # Log to learning engine if done
        if workspace["status"] == "done":
            run_learning(workspace)

    except Exception as e:
        logger.error("[Agent] Cycle failed: %s", e)
        workspace["status"] = "failed"
        workspace["error"] = str(e)
        bus.emit("TASK_FAILED", {"cycle_id": workspace["cycle_id"], "error": str(e)})

    return workspace
