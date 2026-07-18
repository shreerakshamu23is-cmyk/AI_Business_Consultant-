"""
BCOS — Monte Carlo Simulation Engine
=====================================
Runs 10,000 simulated business futures.
Produces probability distributions, risk percentiles, and a "reach target" probability.

No external dependencies — uses Python's stdlib random module only.
"""

import random
import math
import statistics
from typing import Dict, List


def run_monte_carlo(
    revenue: float,
    expenses: float,
    target_margin: float,
    n_simulations: int = 10_000,
    horizon_months: int = 12,
    revenue_volatility: float = 0.08,   # ±8% monthly variation
    expense_volatility: float = 0.05,   # ±5% monthly variation
    revenue_growth_rate: float = 0.005, # 0.5% monthly base growth
) -> Dict:
    """
    Run N Monte Carlo simulations over `horizon_months`.
    Each simulation models a stochastic business trajectory.

    Returns:
        - probability_reach_target: % simulations that hit target margin
        - p10/p50/p90: pessimistic / median / optimistic outcomes
        - histogram_data: bucketed for Plotly chart
        - scenario_narratives: 3 human-readable narratives
    """
    random.seed(None)

    final_margins = []
    final_revenues = []
    cash_runouts = 0
    cash = revenue * 2  # Assume 2 months of cash as starting float

    for _ in range(n_simulations):
        sim_revenue  = revenue
        sim_expenses = expenses
        sim_cash     = cash
        bankrupt     = False

        for month in range(horizon_months):
            # Stochastic revenue: growth + noise
            growth  = 1 + revenue_growth_rate + random.gauss(0, revenue_volatility)
            growth  = max(0.7, min(1.4, growth))  # clamp between -30% and +40%
            sim_revenue *= growth

            # Stochastic expenses: base inflation + noise
            cost_change = 1 + random.gauss(0.002, expense_volatility)
            cost_change = max(0.85, min(1.20, cost_change))
            sim_expenses *= cost_change

            # Monthly profit and cash tracking
            monthly_profit = sim_revenue - sim_expenses
            sim_cash += monthly_profit

            if sim_cash <= 0:
                bankrupt = True
                break

        if not bankrupt:
            margin = ((sim_revenue - sim_expenses) / sim_revenue * 100) if sim_revenue > 0 else 0
            final_margins.append(round(margin, 2))
            final_revenues.append(round(sim_revenue, 0))
        else:
            cash_runouts += 1
            final_margins.append(-100)  # Bankrupt

    # Filter out bankruptcies for distribution stats
    solvent_margins = [m for m in final_margins if m > -50]

    if not solvent_margins:
        solvent_margins = [0.0]

    prob_reach_target = round(
        sum(1 for m in final_margins if m >= target_margin) / n_simulations * 100, 1
    )
    bankruptcy_rate   = round(cash_runouts / n_simulations * 100, 1)

    sorted_margins = sorted(solvent_margins)
    n = len(sorted_margins)
    p10 = sorted_margins[int(n * 0.10)]
    p50 = sorted_margins[int(n * 0.50)]
    p90 = sorted_margins[int(n * 0.90)]
    mean_margin = round(statistics.mean(solvent_margins), 2)

    # Build histogram buckets for Plotly
    hist_data = _build_histogram(final_margins, target_margin)

    # Human narratives for 3 futures
    bear = f"Pessimistic (P10): Margin reaches {p10:.1f}% in 12 months."
    base = f"Base Case (P50): Median outcome is {p50:.1f}% margin."
    bull = f"Optimistic (P90): Best-case scenario is {p90:.1f}% margin."

    return {
        "n_simulations":          n_simulations,
        "horizon_months":         horizon_months,
        "probability_reach_target": prob_reach_target,
        "bankruptcy_rate":        bankruptcy_rate,
        "p10_margin":             p10,
        "p50_margin":             p50,
        "p90_margin":             p90,
        "mean_margin":            mean_margin,
        "target_margin":          target_margin,
        "histogram":              hist_data,
        "scenario_narratives":    [bear, base, bull],
        "verdict": (
            f"There is a {prob_reach_target}% chance your business reaches the {target_margin}% margin target "
            f"within {horizon_months} months. Bankruptcy risk: {bankruptcy_rate}%."
        ),
    }


def _build_histogram(margins: List[float], target_margin: float) -> Dict:
    """Build bucketed data for a Plotly histogram."""
    # Filter extreme bankruptcy values for display
    display = [m for m in margins if m > -50]
    if not display:
        return {"x": [], "colors": []}

    min_m = math.floor(min(display))
    max_m = math.ceil(max(display))
    bucket_size = max(1, (max_m - min_m) // 40)

    buckets = {}
    for m in display:
        bucket = int(m // bucket_size) * bucket_size
        buckets[bucket] = buckets.get(bucket, 0) + 1

    x_vals  = sorted(buckets.keys())
    y_vals  = [buckets[x] for x in x_vals]
    colors  = ["#34d399" if x >= target_margin else "#f87171" for x in x_vals]

    return {"x": x_vals, "y": y_vals, "colors": colors}
