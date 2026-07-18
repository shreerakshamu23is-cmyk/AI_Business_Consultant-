"""
BCOS Advisory Agent
===================
The main entry point that runs the full cognitive loop.
Glues together workspace, event bus, and the intelligence pipeline.
"""

import logging
from bcos.core.workspace import create_workspace
from bcos.core.event_bus import get_event_bus
from bcos.core.state_machine import BCOSStateMachine, BCOSState
from bcos.core.monitor import TaskMonitorAgent
from bcos.core.memory.manager import get_memory_manager
from bcos.lifecycle.engine import determine_mode, determine_stage
from bcos.intelligence.pipeline import (
    run_hypothesis_engine,
    collect_evidence,
    fuse_evidence,
    run_committee_debate,
    run_reflection,
    run_governance,
    run_ceo_synthesis,
    run_learning,
    set_state_machine,
    run_monte_carlo_and_twin,
    run_optimization,
    run_financial_intelligence,
    run_bias_detection,
    run_v2_intelligence,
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
state_machine = BCOSStateMachine()
monitor = TaskMonitorAgent(event_bus=bus, decision_memory=memory_mgr)

# Inject state machine into the pipeline so it uses proper transitions
set_state_machine(state_machine)

def execute_advisory_cycle(
    question: str,
    revenue: float,
    expenses: float,
    cash: float,
    target_margin: float,
    business_name: str = "My Business",
    industry: str = "Retail",
    months_in_business: int = 24,
    margin_history: list = None,
    owner_constraints: list = None,
) -> dict:
    """
    Run a full cognitive cycle end-to-end.
    Returns the final workspace.
    """
    state_machine.reset()
    bus.clear_history()

    # Use Lifecycle Engine to determine operating mode and stage
    current_margin = round(((revenue - expenses) / revenue) * 100, 2) if revenue > 0 else 0.0
    cash_months_remaining = (cash / max(expenses - revenue, 1)) if expenses > revenue else 999
    operating_mode = determine_mode(
        cash_months_remaining=cash_months_remaining,
        margin=current_margin,
        target_margin=target_margin,
    )
    lifecycle_stage = determine_stage(revenue, months_in_business)

    # Determine Tone Profile based on runway and operating mode
    if cash_months_remaining < 3 or operating_mode == "Emergency":
        tone_profile = "SUPPORTIVE_COACH"
    elif operating_mode == "Growth":
        tone_profile = "GROWTH_AMBITION"
    else:
        tone_profile = "PRAGMATIC_OPERATOR"

    workspace = create_workspace(
        business_name=business_name,
        industry=industry,
        current_revenue=revenue,
        current_expenses=expenses,
        current_cash=cash,
        target_margin=target_margin,
        owner_question=question,
        operating_mode=operating_mode,
        lifecycle_stage=lifecycle_stage,
        owner_constraints=owner_constraints,
        tone_profile=tone_profile,
    )

    # Inject margin history for Crisis Early Warning (bug #2 fix)
    if margin_history:
        workspace["margin_history"] = margin_history

    state_machine.transition(BCOSState.OBSERVING, workspace["cycle_id"])
    bus.emit("CYCLE_START", {"cycle_id": workspace["cycle_id"]})
    logger.info("[Agent] Starting cycle %s", workspace["cycle_id"])

    try:
        # v1.5 Safety Checks (Start of cycle)
        workspace = check_cash_runway(workspace)
        workspace = check_goal_validity(workspace)
        workspace = check_crisis_trajectory(workspace)

        # v2.0 Owner Bias Detection (runs early, before pipeline)
        workspace = run_bias_detection(workspace)

        # Pipeline Steps
        workspace = run_hypothesis_engine(workspace)
        workspace = collect_evidence(workspace)       # includes GraphRAG
        workspace = fuse_evidence(workspace)
        workspace = run_committee_debate(workspace)
        workspace = run_reflection(workspace, max_cycles=2)  # includes Bayesian
        workspace = run_governance(workspace)

        # v1.5 Stress Testing
        workspace = run_stress_tests(workspace)

        # v2.0 Advanced Intelligence Steps
        workspace = run_financial_intelligence(workspace)    # Break-Even + Working Capital
        workspace = run_monte_carlo_and_twin(workspace)      # Monte Carlo + Digital Twin
        workspace = run_optimization(workspace)              # OR-Tools Budget Optimizer
        workspace = run_v2_intelligence(workspace)           # Competitor + Peer Cohort + Tax + Industry Plugin

        # Dynamic Trust Engine — update source reliability after cycle
        try:
            from bcos.intelligence.trust_engine import load_trust_scores
            workspace["trust_scores"] = load_trust_scores()
        except Exception:
            pass

        workspace = run_ceo_synthesis(workspace)

        # Log to learning engine if done
        if workspace["status"] == "done":
            run_learning(workspace)
            state_machine.transition(BCOSState.DONE, workspace["cycle_id"])
            # Store in vector memory for future GraphRAG retrieval
            try:
                from bcos.knowledge.vector_store import store_decision
                store_decision(workspace)
            except Exception:
                pass

    except Exception as e:
        logger.error("[Agent] Cycle failed: %s", e)
        workspace["status"] = "failed"
        workspace["error"] = str(e)
        state_machine.transition(BCOSState.TASK_FAILED, workspace["cycle_id"])
        bus.emit("TASK_FAILED", {"cycle_id": workspace["cycle_id"], "error": str(e)})

    return workspace


