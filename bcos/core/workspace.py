"""
BCOS Cognitive Workspace
========================
The shared state object that every module reads from and writes to.
One workspace is created per cognitive cycle.
"""

import copy
import datetime
import uuid


def create_workspace(
    business_name: str = "My Business",
    industry: str = "Retail",
    dna_profile: str = "Startup",
    current_revenue: float = 0,
    current_expenses: float = 0,
    current_cash: float = 0,
    target_margin: float = 25.0,
    operating_mode: str = "Normal",
    lifecycle_stage: str = "Operations",
    owner_question: str = "",
) -> dict:
    """
    Create a fresh workspace for a new cognitive cycle.
    All modules read and write to this dict.
    """
    current_profit = current_revenue - current_expenses
    current_margin = (
        round((current_profit / current_revenue) * 100, 2)
        if current_revenue > 0
        else 0.0
    )
    goal_gap = round(current_margin - target_margin, 2)

    return {
        # Identity
        "cycle_id":         str(uuid.uuid4())[:8],
        "created_at":       datetime.datetime.utcnow().isoformat(),
        "version":          1,

        # Business profile
        "business_name":    business_name,
        "industry":         industry,
        "dna_profile":      dna_profile,
        "lifecycle_stage":  lifecycle_stage,
        "operating_mode":   operating_mode,

        # Financials
        "current_revenue":  current_revenue,
        "current_expenses": current_expenses,
        "current_cash":     current_cash,
        "current_profit":   current_profit,
        "current_margin":   current_margin,
        "target_margin":    target_margin,
        "goal_gap":         goal_gap,
        
        # v1.5 Safety Layers
        "yellow_alerts":        [],
        "cash_runway_months":   999.0,
        "stress_tests":         [],
        "goal_valid":           True,

        # Cognitive fields
        "mission":              "Maximize business success and minimize risk",
        "current_goal":         f"Increase margin to {target_margin}%",
        "owner_question":       owner_question,
        "hypotheses":           [],
        "facts":                [],
        "unknown_facts":        [],
        "evidence":             {},
        "fused_evidence":       {},
        "possible_strategies":  [],
        "rejected_strategies":  [],
        "committee_opinions":   {},
        "reflection_history":   [],
        "confidence":           0,
        "reasoning_trace":      {},
        "final_decision":       "",
        "action_items":         [],

        # Governance
        "governance_passed":    False,
        "governance_failures":  [],
        "governance_warnings":  [],

        # Monitor
        "loop_count":           0,
        "parse_fails":          0,
        "status":               "running",   # running | stuck | done | failed
    }


def snapshot(workspace: dict) -> dict:
    """Return a deep copy of the workspace as a versioned snapshot."""
    snap = copy.deepcopy(workspace)
    snap["version"] = workspace.get("version", 1) + 1
    snap["snapshot_at"] = datetime.datetime.utcnow().isoformat()
    return snap


def get_context_pack(workspace: dict) -> dict:
    """Return a concise summary of the workspace for Gemma prompts."""
    return {
        "business_name":   workspace["business_name"],
        "industry":        workspace["industry"],
        "dna_profile":     workspace["dna_profile"],
        "lifecycle_stage": workspace["lifecycle_stage"],
        "operating_mode":  workspace["operating_mode"],
        "current_margin":  workspace["current_margin"],
        "target_margin":   workspace["target_margin"],
        "goal_gap":        workspace["goal_gap"],
        "current_revenue": workspace["current_revenue"],
        "current_expenses":workspace["current_expenses"],
        "owner_question":  workspace["owner_question"],
    }
