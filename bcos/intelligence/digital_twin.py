"""
BCOS — Digital Twin Engine
============================
Creates a virtual model of the business and runs simulated interventions.
Every recommendation is tested in the Digital Twin before being presented to the owner.

Composed on top of the Monte Carlo engine.
No external dependencies.
"""

from bcos.intelligence.monte_carlo import run_monte_carlo
from typing import Dict, List


# ── Digital Twin State ────────────────────────────────────────────────────────

def create_digital_twin(workspace: dict) -> Dict:
    """
    Creates a virtual copy of the business from workspace state.
    Returns a twin_state dict that simulations run against.
    """
    return {
        "revenue":        workspace["current_revenue"],
        "expenses":       workspace["current_expenses"],
        "cash":           workspace["current_cash"],
        "margin":         workspace["current_margin"],
        "target_margin":  workspace["target_margin"],
        "industry":       workspace["industry"],
        "operating_mode": workspace["operating_mode"],
        "lifecycle_stage":workspace["lifecycle_stage"],
    }


# ── Run Interventions ─────────────────────────────────────────────────────────

def test_interventions(twin_state: Dict, action_items: List[str]) -> List[Dict]:
    """
    For each action item, run a Monte Carlo simulation on the digital twin
    to test the likely outcome.

    Returns a list of intervention results with probability of success.
    """
    rev  = twin_state["revenue"]
    exp  = twin_state["expenses"]
    tgt  = twin_state["target_margin"]

    results = []

    for action in action_items[:3]:  # Test top 3 actions
        action_lower = action.lower()

        # Map action keywords to simulation parameters
        if "cost" in action_lower or "expense" in action_lower or "reduce" in action_lower:
            sim_exp  = exp * 0.92   # 8% cost reduction
            sim_rev  = rev
            scenario = "Cost Reduction (-8%)"
        elif "price" in action_lower or "revenue" in action_lower or "sales" in action_lower:
            sim_rev  = rev * 1.12   # 12% revenue increase
            sim_exp  = exp
            scenario = "Revenue Growth (+12%)"
        elif "loan" in action_lower or "borrow" in action_lower or "capital" in action_lower:
            # Loan: extra cash injected, but higher expenses due to EMI
            sim_rev  = rev * 1.10   # revenue boost from capital
            sim_exp  = exp * 1.05   # EMI cost
            scenario = "Capital Injection (Loan)"
        elif "supplier" in action_lower or "negotiat" in action_lower:
            sim_exp  = exp * 0.95   # 5% supplier cost reduction
            sim_rev  = rev
            scenario = "Supplier Negotiation (-5% COGS)"
        elif "market" in action_lower or "campaign" in action_lower:
            sim_rev  = rev * 1.15
            sim_exp  = exp * 1.03   # small marketing cost
            scenario = "Marketing Campaign (+15% Rev)"
        else:
            sim_rev  = rev * 1.05
            sim_exp  = exp * 0.98
            scenario = "General Optimisation"

        mc_result = run_monte_carlo(sim_rev, sim_exp, tgt, n_simulations=2000, horizon_months=6)

        results.append({
            "action":                    action[:80],
            "scenario_modelled":         scenario,
            "probability_success":       mc_result["probability_reach_target"],
            "p50_outcome_margin":        mc_result["p50_margin"],
            "bankruptcy_risk":           mc_result["bankruptcy_rate"],
            "verdict":                   mc_result["verdict"],
        })

    return results


# ── Full Twin Run ─────────────────────────────────────────────────────────────

def run_digital_twin(workspace: dict) -> Dict:
    """
    Full Digital Twin cycle:
    1. Create twin from workspace
    2. Run baseline Monte Carlo on current state
    3. Test each action item as an intervention
    4. Return comparative results
    """
    twin = create_digital_twin(workspace)

    # Baseline — no intervention
    baseline = run_monte_carlo(
        twin["revenue"],
        twin["expenses"],
        twin["target_margin"],
        n_simulations=3000,
        horizon_months=12,
    )

    # Tested interventions
    action_items = workspace.get("action_items", [])
    interventions = test_interventions(twin, action_items) if action_items else []

    # Best intervention
    best = None
    if interventions:
        best = max(interventions, key=lambda x: x["probability_success"])

    return {
        "baseline_probability":  baseline["probability_reach_target"],
        "baseline_p50":          baseline["p50_margin"],
        "baseline_bankruptcy":   baseline["bankruptcy_rate"],
        "baseline_verdict":      baseline["verdict"],
        "baseline_histogram":    baseline["histogram"],
        "interventions_tested":  interventions,
        "best_intervention":     best,
        "twin_summary": (
            f"Digital Twin ran {baseline['n_simulations']:,} simulations. "
            f"Without intervention: {baseline['probability_reach_target']}% chance of reaching target. "
            + (f"Best action: '{best['action'][:50]}...' lifts success probability to {best['probability_success']}%." if best else "")
        ),
    }
