"""
BCOS Intelligence — Full Cognitive Pipeline
============================================
hypothesis → fusion → committee → reflection → confidence → governance → learning

Each function takes the workspace dict, modifies it, and returns it.
The cognitive loop in agent.py chains these together.
"""

import logging
from bcos.gemma.client import ask_gemma_json
from bcos.gemma.prompts import (
    hypothesis_prompt, committee_prompt,
    reflection_prompt, ceo_synthesis_prompt,
)
from bcos.core.event_bus import get_event_bus
from bcos.core.state_machine import BCOSStateMachine, BCOSState
from bcos.tools.financial import calculate_kpis, compare_to_benchmark, generate_scorecard, generate_alerts
from bcos.tools.simulator import simulate
from bcos.tools.forecast import opportunity_scan
from bcos.tools.registry import select_tools_for_question

logger = logging.getLogger("bcos.intelligence")
bus    = get_event_bus()

# Shared state machine — same instance used by agent.py
_state_machine = None

def set_state_machine(sm: BCOSStateMachine):
    """Called by agent.py to inject the shared state machine."""
    global _state_machine
    _state_machine = sm

def _transition(state: BCOSState, cycle_id: str = ""):
    """Transition state machine if available, otherwise emit directly."""
    if _state_machine:
        _state_machine.transition(state, cycle_id)
    else:
        bus.emit("STATE_CHANGE", {"to": state.value, "cycle_id": cycle_id})

# ── GOVERNANCE RULES ──────────────────────────────────────────────────────────

GOVERNANCE_RULES = {
    "budget_cap":           500_000,
    "max_loan_interest":    14.0,
    "require_approval_above": 200_000,
    "no_layoffs":           True,
    "max_expense_ratio":    85.0,
}


# ── 1. HYPOTHESIS ENGINE ──────────────────────────────────────────────────────

def run_hypothesis_engine(workspace: dict) -> dict:
    """Generate 5 root-cause hypotheses before collecting any evidence."""
    _transition(BCOSState.HYPOTHESIZING, workspace["cycle_id"])

    from bcos.core.workspace import get_context_pack
    context = get_context_pack(workspace)

    system, user = hypothesis_prompt(
        context_pack=context,
        goal_gap=workspace["goal_gap"],
        operating_mode=workspace["operating_mode"],
    )

    hypotheses = ask_gemma_json(user, system=system)
    if isinstance(hypotheses, dict) and hypotheses.get("parse_error"):
        workspace["parse_fails"] += 1
        bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
        hypotheses = _default_hypotheses(workspace)

    workspace["hypotheses"] = hypotheses if isinstance(hypotheses, list) else [hypotheses]
    logger.info("[Hypothesis] Generated %d hypotheses", len(workspace["hypotheses"]))
    bus.emit("HYPOTHESES_READY", {"cycle_id": workspace["cycle_id"], "count": len(workspace["hypotheses"])})
    return workspace


def _default_hypotheses(workspace: dict) -> list:
    """Fallback hypotheses when Gemma fails."""
    return [
        {"hypothesis": "High expense ratio is compressing margin", "priority": 1, "likelihood": "High", "domain": "CFO"},
        {"hypothesis": "Pricing is below market average", "priority": 2, "likelihood": "Medium", "domain": "CMO"},
        {"hypothesis": "Operational inefficiencies raising costs", "priority": 3, "likelihood": "Medium", "domain": "COO"},
        {"hypothesis": "Seasonal demand dip reducing revenue", "priority": 4, "likelihood": "Low", "domain": "CMO"},
        {"hypothesis": "Supplier cost increase not passed to customers", "priority": 5, "likelihood": "Low", "domain": "CFO"},
    ]


# ── 2. EVIDENCE COLLECTION ────────────────────────────────────────────────────

def collect_evidence(workspace: dict) -> dict:
    """Run analytical tools and collect evidence for each hypothesis."""
    _transition(BCOSState.COLLECTING, workspace["cycle_id"])

    # Use Tool Registry to decide which tools to run
    selected_tools = select_tools_for_question(workspace.get("owner_question", ""))
    logger.info("[Evidence] Tool Registry selected: %s", selected_tools)

    rev  = workspace["current_revenue"]
    exp  = workspace["current_expenses"]
    ind  = workspace["industry"]
    stage = workspace["lifecycle_stage"]

    # Always run core KPIs
    kpis = calculate_kpis(rev, exp)
    bench = compare_to_benchmark(kpis["margin"], kpis["health_score"], ind)
    scorecard = generate_scorecard(rev, exp, kpis["margin"], kpis["health_score"], kpis["risk_level"], ind)
    alerts = generate_alerts(kpis["margin"], kpis["expense_ratio"], kpis["health_score"])
    opportunities = opportunity_scan(ind, stage)

    # Run simulation for the owner's question if it mentions a scenario
    simulation = None
    q = workspace.get("owner_question", "").lower()
    if "loan" in q:
        simulation = simulate(rev, exp, loan_amount=100000, loan_interest_pct=12)
    elif "price" in q:
        simulation = simulate(rev, exp, price_change_pct=10)
    elif "cost" in q or "expense" in q:
        simulation = simulate(rev, exp, expense_reduction_pct=10)

    workspace["evidence"] = {
        "kpis":          kpis,
        "benchmark":     bench,
        "scorecard":     scorecard,
        "alerts":        alerts,
        "opportunities": opportunities,
        "simulation":    simulation,
    }

    logger.info("[Evidence] Collected %d data sources", len(workspace["evidence"]))
    bus.emit("EVIDENCE_COLLECTED", {"cycle_id": workspace["cycle_id"]})
    return workspace


# ── 3. EVIDENCE FUSION ────────────────────────────────────────────────────────

def fuse_evidence(workspace: dict) -> dict:
    """Merge evidence, flag contradictions, build unified evidence object."""
    _transition(BCOSState.FUSING, workspace["cycle_id"])

    ev = workspace["evidence"]
    kpis = ev.get("kpis", {})
    bench = ev.get("benchmark", {})

    contradictions = []
    if kpis.get("margin", 0) > 25 and bench.get("verdict") == "Below industry average":
        contradictions.append("Margin seems high but below industry — check industry selection")

    trust_scores = {
        "kpis":          1.0,
        "benchmark":     0.88,
        "scorecard":     0.85,
        "alerts":        1.0,
        "simulation":    0.90 if ev.get("simulation") else None,
        "opportunities": 0.70,
    }

    workspace["fused_evidence"] = {
        "summary": {
            "margin":        kpis.get("margin"),
            "health_score":  kpis.get("health_score"),
            "risk_level":    kpis.get("risk_level"),
            "expense_ratio": kpis.get("expense_ratio"),
            "vs_industry":   bench.get("margin_vs_industry"),
            "alert_count":   len(ev.get("alerts", [])),
        },
        "details":        ev,
        "contradictions": contradictions,
        "trust_scores":   {k: v for k, v in trust_scores.items() if v is not None},
    }

    bus.emit("EVIDENCE_FUSED", {"cycle_id": workspace["cycle_id"]})
    return workspace


# ── 4. COMMITTEE DEBATE ───────────────────────────────────────────────────────

def run_committee_debate(workspace: dict) -> dict:
    """Run CFO, CMO, COO, and Devil's Advocate debate in sequence."""
    _transition(BCOSState.DEBATING, workspace["cycle_id"])

    opinions = {}
    personas = ["CFO", "CMO", "COO", "Devil's Advocate"]

    for persona in personas:
        bus.emit("DEBATE_PERSONA", {"cycle_id": workspace["cycle_id"], "persona": persona})
        system, user = committee_prompt(
            persona=persona,
            dna_profile=workspace["dna_profile"],
            operating_mode=workspace["operating_mode"],
            fused_evidence=workspace["fused_evidence"]["summary"],
            hypotheses=workspace["hypotheses"],
            plan=workspace.get("possible_strategies", ["No plan yet"]),
        )
        result = ask_gemma_json(user, system=system)
        if isinstance(result, dict) and result.get("parse_error"):
            workspace["parse_fails"] += 1
            bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
            result = _default_opinion(persona)
        opinions[persona] = result
        logger.info("[Committee] %s: %s", persona, result.get("position", "?"))

    workspace["committee_opinions"] = opinions
    bus.emit("DEBATE_COMPLETE", {"cycle_id": workspace["cycle_id"]})
    return workspace


def _default_opinion(persona: str) -> dict:
    defaults = {
        "CFO": {"persona": "CFO", "position": "Conditional", "reasoning": "Need more financial data", "risk_flagged": "Cash flow uncertainty", "alternative": "Start with smaller scale", "confidence": 60},
        "CMO": {"persona": "CMO", "position": "Conditional", "reasoning": "Market signals are mixed", "risk_flagged": "Demand uncertainty", "alternative": "Test with limited pilot", "confidence": 55},
        "COO": {"persona": "COO", "position": "Conditional", "reasoning": "Operational feasibility unclear", "risk_flagged": "Execution complexity", "alternative": "Phase the implementation", "confidence": 58},
        "Devil's Advocate": {"persona": "Devil's Advocate", "position": "Reject", "reasoning": "Plan has untested assumptions", "risk_flagged": "Unknown unknowns", "alternative": "Gather more evidence first", "confidence": 40},
    }
    return defaults.get(persona, {"persona": persona, "position": "Conditional", "reasoning": "Analysis pending", "risk_flagged": "None", "alternative": "None", "confidence": 50})


# ── 5. RECURSIVE REFLECTION ───────────────────────────────────────────────────

def run_reflection(workspace: dict, max_cycles: int = 3) -> dict:
    """Reason → Critique → Improve until confidence ≥ 80% or max_cycles reached."""
    _transition(BCOSState.REFLECTING, workspace["cycle_id"])

    draft_strategy = {
        "question":      workspace["owner_question"],
        "goal":          workspace["current_goal"],
        "goal_gap":      workspace["goal_gap"],
        "hypotheses":    workspace["hypotheses"][:2],
        "initial_plan":  "To be refined by reflection",
    }

    opinions_list = list(workspace["committee_opinions"].values())

    for cycle in range(1, max_cycles + 1):
        workspace["loop_count"] += 1
        bus.emit("LOOP_TICK", {"cycle_id": workspace["cycle_id"]})
        bus.emit("REFLECTION_CYCLE", {"cycle_id": workspace["cycle_id"], "cycle_n": cycle})

        system, user = reflection_prompt(
            draft_strategy=draft_strategy,
            committee_opinions=opinions_list,
            cycle_n=cycle,
            max_cycles=max_cycles,
        )
        result = ask_gemma_json(user, system=system)

        if isinstance(result, dict) and result.get("parse_error"):
            workspace["parse_fails"] += 1
            bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
            result = {"cycle": cycle, "flaw_identified": "Parse error", "improvement": "Retry", "revised_confidence": 65, "ready_for_governance": cycle >= 2}

        confidence = result.get("revised_confidence", 65)
        workspace["confidence"] = confidence
        workspace["reflection_history"].append(result)

        bus.emit("CONFIDENCE_UPDATE", {"cycle_id": workspace["cycle_id"], "confidence": confidence})
        logger.info("[Reflection] Cycle %d — Confidence: %d%%", cycle, confidence)

        if result.get("revised_strategy"):
            draft_strategy = result["revised_strategy"]

        if confidence >= 80 or result.get("ready_for_governance"):
            logger.info("[Reflection] Confidence ≥ 80%% — passing to Governance")
            break

    workspace["possible_strategies"] = [draft_strategy]
    return workspace


# ── 6. GOVERNANCE ENGINE ──────────────────────────────────────────────────────

def run_governance(workspace: dict) -> dict:
    """Hard rule checks. Blocks strategies that violate financial or policy rules."""
    _transition(BCOSState.GOVERNING, workspace["cycle_id"])

    failures = []
    warnings = []
    ev = workspace.get("evidence", {})
    kpis = ev.get("kpis", {})
    sim  = ev.get("simulation", {})

    # Check 1: Net loss
    proj = sim.get("projected", {}) if sim else {}
    if proj.get("profit", 0) < 0:
        failures.append("🔴 Governance BLOCK: Strategy leads to projected net loss")

    # Check 2: Expense ratio
    expense_ratio = kpis.get("expense_ratio", 0)
    if expense_ratio > GOVERNANCE_RULES["max_expense_ratio"]:
        warnings.append(f"🟡 Warning: Expense ratio {expense_ratio:.1f}% exceeds 85% threshold")

    # Check 3: High loan interest (detect from owner question)
    q = workspace.get("owner_question", "").lower()
    if "loan" in q or "interest" in q or "borrow" in q:
        import re
        pcts = re.findall(r'(\d+(?:\.\d+)?)\s*%', q)
        for pct_str in pcts:
            pct_val = float(pct_str)
            if pct_val > GOVERNANCE_RULES["max_loan_interest"]:
                failures.append(f"🔴 Governance BLOCK: Mentioned interest rate {pct_val}% exceeds {GOVERNANCE_RULES['max_loan_interest']}% policy limit")

    workspace["governance_passed"]   = len(failures) == 0
    workspace["governance_failures"] = failures
    workspace["governance_warnings"] = warnings

    if failures:
        bus.emit("GOVERNANCE_FAIL", {"cycle_id": workspace["cycle_id"], "reason": failures[0]})
    bus.emit("GOVERNANCE_COMPLETE", {"cycle_id": workspace["cycle_id"], "passed": workspace["governance_passed"]})
    logger.info("[Governance] Passed: %s | Failures: %d", workspace["governance_passed"], len(failures))
    return workspace


# ── 7. CEO SYNTHESIS ──────────────────────────────────────────────────────────

def run_ceo_synthesis(workspace: dict) -> dict:
    """Final CEO synthesis — produces the full Reasoning Trace."""
    _transition(BCOSState.SYNTHESIZING, workspace["cycle_id"])

    from bcos.core.workspace import get_context_pack
    system, user = ceo_synthesis_prompt(
        context=get_context_pack(workspace),
        hypotheses=workspace["hypotheses"],
        evidence=workspace["fused_evidence"].get("summary", {}),
        debate=workspace["committee_opinions"],
        governance={
            "passed":   workspace["governance_passed"],
            "failures": workspace["governance_failures"],
            "warnings": workspace["governance_warnings"],
        },
        reflection_history=workspace["reflection_history"],
    )

    trace = ask_gemma_json(user, system=system)
    if isinstance(trace, dict) and trace.get("parse_error"):
        workspace["parse_fails"] += 1
        bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
        trace = _default_trace(workspace)

    workspace["reasoning_trace"] = trace
    workspace["final_decision"]  = trace.get("final_decision", "Analysis complete. Review the reasoning trace.")
    workspace["confidence"]      = trace.get("confidence_score", workspace["confidence"])
    workspace["action_items"]    = trace.get("action_items", [])
    workspace["status"]          = "done"

    bus.emit("CYCLE_COMPLETE", {
        "cycle_id":   workspace["cycle_id"],
        "confidence": workspace["confidence"],
    })
    logger.info("[CEO] Final decision ready. Confidence: %d%%", workspace["confidence"])
    return workspace


def _default_trace(workspace: dict) -> dict:
    return {
        "question":            workspace["owner_question"],
        "goal":                workspace["current_goal"],
        "goal_gap":            workspace["goal_gap"],
        "hypotheses_generated":workspace["hypotheses"],
        "evidence_used":       list(workspace["fused_evidence"].get("summary", {}).keys()),
        "evidence_ignored":    [],
        "experts_consulted":   ["CFO", "CMO", "COO", "Devil's Advocate"],
        "conflicts_found":     workspace["fused_evidence"].get("contradictions", []),
        "governance_checks":   workspace["governance_failures"] + workspace["governance_warnings"],
        "stress_tests":        [],
        "confidence_score":    workspace["confidence"],
        "final_decision":      "Based on analysis: review the committee opinions and apply the highest-confidence recommendation.",
        "action_items":        ["Review scorecard priorities", "Monitor expense ratio", "Follow up in 2 weeks"],
    }


# ── 8. LEARNING ENGINE ────────────────────────────────────────────────────────

def run_learning(workspace: dict, owner_approved: bool = None) -> dict:
    """Log the decision to memory for future reasoning."""
    import json, os, datetime

    record = {
        "cycle_id":       workspace["cycle_id"],
        "timestamp":      datetime.datetime.utcnow().isoformat(),
        "question":       workspace["owner_question"],
        "final_decision": workspace["final_decision"],
        "confidence":     workspace["confidence"],
        "governance_passed": workspace["governance_passed"],
        "owner_approved": owner_approved,
        "loop_count":     workspace["loop_count"],
    }

    os.makedirs(".bcos_memory", exist_ok=True)
    path = ".bcos_memory/decision_log.jsonl"
    with open(path, "a") as f:
        f.write(json.dumps(record) + "\n")

    logger.info("[Learning] Decision logged to %s", path)
    bus.emit("LEARNING_COMPLETE", {"cycle_id": workspace["cycle_id"]})
    return workspace
