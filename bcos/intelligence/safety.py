"""
BCOS Safety & Protection Layers (v1.5)
======================================
Contains the advanced financial intelligence safety nets:
- Cash Runway Engine
- Goal Validity Engine
- Crisis Early Warning System
- Stress Tester
"""

import logging
import random
from bcos.tools.financial import get_benchmark
from bcos.core.event_bus import get_event_bus

logger = logging.getLogger("bcos.safety")
bus = get_event_bus()

# ── 1. Cash Runway Engine ──────────────────────────────────────────────────────

def check_cash_runway(workspace: dict) -> dict:
    """Calculates months of survival and adjusts operating mode."""
    cash = workspace.get("current_cash", 0)
    rev  = workspace.get("current_revenue", 0)
    exp  = workspace.get("current_expenses", 0)
    
    burn_rate = exp - rev
    months_remaining = float("inf")
    
    if burn_rate > 0:
        months_remaining = round(cash / burn_rate, 1)
        workspace["cash_runway_months"] = months_remaining
    else:
        # Cash flow positive
        workspace["cash_runway_months"] = 999.0

    # Adjust mode automatically based on runway
    old_mode = workspace["operating_mode"]
    if months_remaining < 3:
        workspace["operating_mode"] = "Emergency"
        workspace["yellow_alerts"].append("🔴 EMERGENCY: Cash runway under 3 months. Expansion blocked.")
    elif months_remaining < 6:
        workspace["operating_mode"] = "Pre-Emergency"
        workspace["yellow_alerts"].append("🟡 WARNING: Cash runway under 6 months. High caution advised.")
        
    if old_mode != workspace["operating_mode"]:
        bus.emit("OPERATING_MODE_UPDATE", {
            "cycle_id": workspace["cycle_id"],
            "mode": workspace["operating_mode"],
            "days_in_mode": 0
        })
        
    return workspace


# ── 2. Goal Validity Engine ────────────────────────────────────────────────────

def check_goal_validity(workspace: dict) -> dict:
    """Ensures the target margin is mathematically and practically sound."""
    target = workspace.get("target_margin", 0)
    ind    = workspace.get("industry", "General")
    bench  = get_benchmark(ind)
    
    # If the target is ridiculously above industry average, flag it
    max_realistic = bench["avg_margin"] * 1.5
    
    if target > max_realistic:
        warning = (
            f"🟡 GOAL VALIDITY: Target margin of {target}% is highly unrealistic "
            f"for the {ind} industry (average is {bench['avg_margin']}%). "
            f"Consider an interim goal of {round(max_realistic, 1)}%."
        )
        workspace["yellow_alerts"].append(warning)
        workspace["goal_valid"] = False
        bus.emit("GOAL_GAP_UPDATE", {"cycle_id": workspace["cycle_id"], "is_valid": False})
    else:
        workspace["goal_valid"] = True
        
    return workspace


# ── 3. Crisis Early Warning System ─────────────────────────────────────────────

def check_crisis_trajectory(workspace: dict) -> dict:
    """Detects downward trajectories before cash runs out."""
    # In a real system, we'd read this from historical memory.
    # For this MVP simulation, we'll assume a dummy history if none provided.
    history = workspace.get("margin_history", [])
    
    if len(history) >= 3:
        # Check for 3 consecutive drops
        if history[-1] < history[-2] < history[-3]:
            workspace["yellow_alerts"].append(
                "🟡 CRISIS WARNING: Margin has declined for 3 consecutive periods. Immediate review required."
            )
            
    return workspace


# ── 4. Stress Testing Module ───────────────────────────────────────────────────

def run_stress_tests(workspace: dict) -> dict:
    """Subjects the current scenario to 3 failure states."""
    rev = workspace.get("current_revenue", 0)
    exp = workspace.get("current_expenses", 0)
    
    # Scenario 1: 20% Revenue Shock
    shock_rev = rev * 0.8
    s1_profit = shock_rev - exp
    s1_pass   = s1_profit >= 0
    
    # Scenario 2: 15% Cost Spike
    spike_exp = exp * 1.15
    s2_profit = rev - spike_exp
    s2_pass   = s2_profit >= 0
    
    # Scenario 3: 45 day liquidity delay (Cash buffer check)
    cash = workspace.get("current_cash", 0)
    s3_pass = cash >= (exp * 1.5)
    
    workspace["stress_tests"] = [
        {"scenario": "Revenue Shock (-20%)", "result": "PASS" if s1_pass else "FAIL"},
        {"scenario": "Cost Spike (+15%)", "result": "PASS" if s2_pass else "FAIL"},
        {"scenario": "Liquidity Delay (45 days)", "result": "PASS" if s3_pass else "FAIL"}
    ]
    
    if not all([s1_pass, s2_pass, s3_pass]):
        logger.warning("[StressTest] One or more scenarios failed.")
        
    return workspace
