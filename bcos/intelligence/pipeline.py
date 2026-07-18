"""
BCOS Intelligence — Full Cognitive Pipeline
============================================
hypothesis → GraphRAG → evidence → fusion → committee → reflection (Bayesian) → governance →
Monte Carlo → Digital Twin → OR-Tools → Break-Even → Working Capital → CEO synthesis → learning

Each function takes the workspace dict, modifies it, and returns it.
The cognitive loop in agent.py chains these together.
"""

import logging
from bcos.gemma.client import ask_gemma_json
from bcos.gemma.prompts import (
    hypothesis_prompt, committee_initial_prompt,
    devils_advocate_critique_prompt, committee_rebuttal_prompt,
    reflection_prompt, ceo_synthesis_prompt,
)
from bcos.core.event_bus import get_event_bus
from bcos.core.state_machine import BCOSStateMachine, BCOSState
from bcos.tools.financial import (
    calculate_kpis, compare_to_benchmark, generate_scorecard,
    generate_alerts, calculate_breakeven, calculate_working_capital
)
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

    # ── GraphRAG: Semantic retrieval + Knowledge Graph context ───────────────────
    try:
        from bcos.knowledge.vector_store import graphrag_retrieve
        graphrag_context = graphrag_retrieve(workspace.get("owner_question", ""), workspace)
        workspace["graphrag_context"] = graphrag_context
        workspace["kg_insights"]      = graphrag_context.get("kg_insights")
        bus.emit("GRAPHRAG_COMPLETE", {"cycle_id": workspace["cycle_id"],
                                       "has_context": graphrag_context.get("has_context")})
        logger.info("[GraphRAG] Retrieved context. Has history: %s", graphrag_context.get("has_context"))
    except Exception as e:
        logger.warning("[GraphRAG] Skipped: %s", e)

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
    """Run CFO, CMO, COO, and Devil's Advocate debate in a multi-turn boardroom style."""
    _transition(BCOSState.DEBATING, workspace["cycle_id"])

    initial_opinions = {}
    personas = ["CFO", "CMO", "COO"]
    constraints = workspace.get("owner_constraints", [])

    # Round 1: CFO, CMO, COO initial assessments
    for persona in personas:
        bus.emit("DEBATE_PERSONA", {"cycle_id": workspace["cycle_id"], "persona": f"{persona} (Initial)"})
        system, user = committee_initial_prompt(
            persona=persona,
            dna_profile=workspace["dna_profile"],
            operating_mode=workspace["operating_mode"],
            fused_evidence=workspace["fused_evidence"]["summary"],
            hypotheses=workspace["hypotheses"],
            constraints=constraints,
        )
        result = ask_gemma_json(user, system=system)
        if isinstance(result, dict) and result.get("parse_error"):
            workspace["parse_fails"] += 1
            bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
            result = _default_opinion(persona)
        initial_opinions[persona] = result
        logger.info("[Committee] %s Initial: %s", persona, result.get("position", "?"))

    # Round 2: Devil's Advocate critique
    bus.emit("DEBATE_PERSONA", {"cycle_id": workspace["cycle_id"], "persona": "Devil's Advocate"})
    da_system, da_user = devils_advocate_critique_prompt(
        dna_profile=workspace["dna_profile"],
        operating_mode=workspace["operating_mode"],
        fused_evidence=workspace["fused_evidence"]["summary"],
        hypotheses=workspace["hypotheses"],
        initial_opinions=initial_opinions,
        constraints=constraints,
    )
    da_result = ask_gemma_json(da_user, system=da_system)
    if isinstance(da_result, dict) and da_result.get("parse_error"):
        workspace["parse_fails"] += 1
        bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
        da_result = _default_opinion("Devil's Advocate")
    logger.info("[Committee] Devil's Advocate: %s", da_result.get("position", "?"))

    # Round 3: CFO, CMO, COO rebuttals and adjustments
    final_opinions = {}
    for persona in personas:
        bus.emit("DEBATE_PERSONA", {"cycle_id": workspace["cycle_id"], "persona": f"{persona} (Rebuttal)"})
        reb_system, reb_user = committee_rebuttal_prompt(
            persona=persona,
            dna_profile=workspace["dna_profile"],
            operating_mode=workspace["operating_mode"],
            fused_evidence=workspace["fused_evidence"]["summary"],
            initial_opinion=initial_opinions[persona],
            devils_advocate_critique=da_result,
            constraints=constraints,
        )
        result = ask_gemma_json(reb_user, system=reb_system)
        if isinstance(result, dict) and result.get("parse_error"):
            workspace["parse_fails"] += 1
            bus.emit("GEMMA_PARSE_FAIL", {"cycle_id": workspace["cycle_id"]})
            result = initial_opinions[persona]  # Fallback to initial
        final_opinions[persona] = result
        logger.info("[Committee] %s Final: %s", persona, result.get("position", "?"))

    # Synthesize everything for the reflection stage
    workspace["committee_opinions"] = {
        "CFO": final_opinions["CFO"],
        "CMO": final_opinions["CMO"],
        "COO": final_opinions["COO"],
        "Devil's Advocate": da_result
    }
    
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

    # ── Bayesian Confidence Update ──────────────────────────────────────────────
    try:
        from bcos.intelligence.bayesian import (
            estimate_prior_from_memory, build_evidence_signals, bayesian_confidence_update
        )
        prior   = estimate_prior_from_memory()
        signals = build_evidence_signals(workspace)
        bayesian_result = bayesian_confidence_update(prior, signals)
        workspace["bayesian_confidence"] = bayesian_result
        # Blend Bayesian posterior with LLM confidence (60/40 weight)
        llm_confidence      = workspace["confidence"]
        bayesian_confidence = bayesian_result["posterior_confidence"]
        workspace["confidence"] = round(0.6 * bayesian_confidence + 0.4 * llm_confidence, 1)
        bus.emit("BAYESIAN_UPDATE", {"cycle_id": workspace["cycle_id"],
                                     "prior": prior,
                                     "posterior": workspace["confidence"]})
        logger.info("[Bayesian] Confidence updated: prior=%.1f → posterior=%.1f",
                    prior, workspace["confidence"])
    except Exception as e:
        logger.warning("[Bayesian] Skipped: %s", e)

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
        tone_profile=workspace.get("tone_profile", "Standard"),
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


# ── NEW: MONTE CARLO + DIGITAL TWIN ─────────────────────────────────────────────────

def run_monte_carlo_and_twin(workspace: dict) -> dict:
    """Run Monte Carlo simulation + Digital Twin on the workspace."""
    try:
        from bcos.intelligence.monte_carlo import run_monte_carlo
        from bcos.intelligence.digital_twin import run_digital_twin

        bus.emit("MONTE_CARLO_START", {"cycle_id": workspace["cycle_id"]})

        # Baseline Monte Carlo
        mc_result = run_monte_carlo(
            revenue=workspace["current_revenue"],
            expenses=workspace["current_expenses"],
            target_margin=workspace["target_margin"],
            n_simulations=5000,
            horizon_months=12,
        )
        workspace["monte_carlo"] = mc_result
        logger.info("[MonteCarlo] P(reach target)=%.1f%% Bankruptcy risk=%.1f%%",
                    mc_result["probability_reach_target"], mc_result["bankruptcy_rate"])

        # Digital Twin (tests action items through simulations)
        twin_result = run_digital_twin(workspace)
        workspace["digital_twin"] = twin_result
        logger.info("[DigitalTwin] Baseline probability: %.1f%%", twin_result["baseline_probability"])

        bus.emit("MONTE_CARLO_COMPLETE", {
            "cycle_id":    workspace["cycle_id"],
            "probability": mc_result["probability_reach_target"],
        })
    except Exception as e:
        logger.warning("[MonteCarlo] Skipped: %s", e)

    return workspace


# ── NEW: OR-TOOLS OPTIMIZER ──────────────────────────────────────────────────────────

def run_optimization(workspace: dict) -> dict:
    """Run OR-Tools budget optimizer to find optimal resource allocation."""
    try:
        from bcos.intelligence.optimizer import run_budget_optimizer

        # Use cash as total budget, capped at 25% of cash reserves
        cash   = workspace["current_cash"]
        budget = min(cash * 0.25, workspace["current_revenue"] * 0.50)
        if budget <= 0:
            return workspace

        opt_result = run_budget_optimizer(
            total_budget=budget,
            revenue=workspace["current_revenue"],
            expenses=workspace["current_expenses"],
            industry=workspace["industry"],
            operating_mode=workspace["operating_mode"],
        )
        workspace["optimization"] = opt_result
        bus.emit("OPTIMIZATION_COMPLETE", {
            "cycle_id": workspace["cycle_id"],
            "method":   opt_result.get("method", "?"),
            "top_lever":opt_result.get("top_lever", "?"),
        })
        logger.info("[Optimizer] Method: %s | Top lever: %s | Budget: ₹%.0f",
                    opt_result["method"], opt_result["top_lever"], budget)
    except Exception as e:
        logger.warning("[Optimizer] Skipped: %s", e)

    return workspace


# ── NEW: BREAK-EVEN + WORKING CAPITAL ─────────────────────────────────────────────

def run_financial_intelligence(workspace: dict) -> dict:
    """Run Break-Even Engine and Working Capital Engine."""
    try:
        rev = workspace["current_revenue"]
        exp = workspace["current_expenses"]

        workspace["breakeven"]       = calculate_breakeven(rev, exp)
        workspace["working_capital"] = calculate_working_capital(rev)

        bep = workspace["breakeven"]
        wc  = workspace["working_capital"]

        # Add to yellow alerts if below break-even
        if bep.get("gap_to_breakeven", 0) < 0:
            workspace.setdefault("yellow_alerts", []).append(
                f"⚠️ Below Break-Even: {bep.get('verdict', '')}"
            )

        logger.info("[FinancialIntel] BEP: ₹%.0f | CCC: %d days",
                    bep.get("break_even_revenue", 0),
                    wc.get("cash_conversion_cycle", 0))
    except Exception as e:
        logger.warning("[FinancialIntel] Skipped: %s", e)

    return workspace


# ── NEW: OWNER BIAS DETECTION ────────────────────────────────────────────────────────

def run_bias_detection(workspace: dict) -> dict:
    """Detect owner decision biases from history."""
    try:
        from bcos.intelligence.bias_detector import detect_owner_biases
        bias_result = detect_owner_biases(workspace.get("owner_question", ""))
        workspace["bias_alerts"] = bias_result
        if bias_result:
            logger.info("[BiasDetector] Detected %d bias(es)", bias_result.get("biases_detected", 0))
    except Exception as e:
        logger.warning("[BiasDetector] Skipped: %s", e)

    return workspace


# ── NEW: v2.0 FULL INTELLIGENCE BUNDLE ──────────────────────────────────────

def run_v2_intelligence(workspace: dict) -> dict:
    """Run all v2.0 intelligence modules: Competitor, Peer Cohort, Tax, Industry Plugin."""

    rev    = workspace["current_revenue"]
    exp    = workspace["current_expenses"]
    margin = workspace["current_margin"]
    exp_r  = round((exp / max(rev, 1)) * 100, 1)
    ind    = workspace["industry"]
    stage  = workspace["lifecycle_stage"]
    mode   = workspace["operating_mode"]

    # Competitor Intelligence
    try:
        from bcos.intelligence.competitor import assess_competitive_threats
        competitor_data = assess_competitive_threats(ind, margin, mode)
        workspace["competitor_intelligence"] = competitor_data
        bus.emit("COMPETITOR_INTEL", {"cycle_id": workspace["cycle_id"],
                                       "threat_level": competitor_data["threat_level"]})
        logger.info("[CompetitorIntel] Threat level: %s", competitor_data["threat_level"])
    except Exception as e:
        logger.warning("[CompetitorIntel] Skipped: %s", e)

    # Peer Cohort Benchmarking
    try:
        from bcos.intelligence.peer_cohort import run_peer_cohort_benchmark
        cohort_data = run_peer_cohort_benchmark(ind, stage, rev, margin)
        workspace["peer_cohort"] = cohort_data
        bus.emit("PEER_COHORT", {"cycle_id": workspace["cycle_id"],
                                  "percentile": cohort_data["percentile"]})
        logger.info("[PeerCohort] %s vs peers: %s", ind, cohort_data["percentile"])
    except Exception as e:
        logger.warning("[PeerCohort] Skipped: %s", e)

    # Tax & GST Calendar
    try:
        from bcos.intelligence.tax_calendar import get_compliance_alerts
        tax_data = get_compliance_alerts()
        workspace["tax_calendar"] = tax_data
        if tax_data.get("has_urgent"):
            workspace.setdefault("yellow_alerts", []).append(
                f"🧾 Tax Alert: {tax_data['summary']}"
            )
        bus.emit("TAX_CALENDAR", {"cycle_id": workspace["cycle_id"],
                                   "alert_count": tax_data["alert_count"]})
        logger.info("[TaxCalendar] %d compliance alert(s)", tax_data["alert_count"])
    except Exception as e:
        logger.warning("[TaxCalendar] Skipped: %s", e)

    # Industry Plugin
    try:
        from bcos.intelligence.industry_plugins import get_industry_insights
        plugin_data = get_industry_insights(ind, margin, exp_r)
        workspace["industry_plugin"] = plugin_data
        # Add triggered red flags to yellow alerts
        for flag in plugin_data.get("red_flags_triggered", []):
            workspace.setdefault("yellow_alerts", []).append(f"🏭 Industry Alert: {flag}")
        bus.emit("INDUSTRY_PLUGIN", {"cycle_id": workspace["cycle_id"], "industry": ind})
        logger.info("[IndustryPlugin] Loaded %s plugin", ind)
    except Exception as e:
        logger.warning("[IndustryPlugin] Skipped: %s", e)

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
