"""
BCOS Forecast Engine
====================
Simple 6-month revenue and expense forecast using linear trend.
No ML — uses moving average growth rate from historical data.
"""

from typing import List
import datetime


def forecast_6_months(monthly_revenue: List[float], monthly_expenses: List[float]) -> dict:
    """
    Generate a 6-month forward forecast from historical monthly data.

    Args:
        monthly_revenue:  List of monthly revenue figures (most recent last)
        monthly_expenses: List of monthly expense figures (most recent last)

    Returns:
        Dict with projected monthly revenue, expenses, profit, margin for 6 months.
    """
    if len(monthly_revenue) < 2:
        return {"error": "Need at least 2 months of history to forecast"}

    rev_growth  = _avg_growth_rate(monthly_revenue)
    exp_growth  = _avg_growth_rate(monthly_expenses)

    last_rev = monthly_revenue[-1]
    last_exp = monthly_expenses[-1]

    months = []
    for i in range(1, 7):
        proj_rev = last_rev * ((1 + rev_growth) ** i)
        proj_exp = last_exp * ((1 + exp_growth) ** i)
        proj_profit = proj_rev - proj_exp
        proj_margin = (proj_profit / proj_rev * 100) if proj_rev > 0 else 0

        # Label the month
        future_date = datetime.date.today() + datetime.timedelta(days=30 * i)
        label = future_date.strftime("%b %Y")

        months.append({
            "month":    label,
            "revenue":  round(proj_rev, 2),
            "expenses": round(proj_exp, 2),
            "profit":   round(proj_profit, 2),
            "margin":   round(proj_margin, 2),
        })

    trend = "Growing" if rev_growth > 0.01 else "Declining" if rev_growth < -0.01 else "Stable"

    return {
        "months":          months,
        "revenue_growth":  round(rev_growth * 100, 2),
        "expense_growth":  round(exp_growth * 100, 2),
        "trend_direction": trend,
        "months_history":  len(monthly_revenue),
    }


def _avg_growth_rate(series: List[float]) -> float:
    """Calculate average month-over-month growth rate."""
    if len(series) < 2:
        return 0.0
    rates = []
    for i in range(1, len(series)):
        if series[i - 1] > 0:
            rates.append((series[i] - series[i - 1]) / series[i - 1])
    return sum(rates) / len(rates) if rates else 0.0


def opportunity_scan(industry: str, lifecycle_stage: str) -> list:
    """
    Return a list of proactive opportunities based on industry and stage.
    MVP: hardcoded seasonal/market signals. v2.0: live API feeds.
    """
    import datetime
    month = datetime.date.today().month

    opportunities = []

    # Festival/seasonal signals
    if month in (9, 10):
        opportunities.append({
            "type":        "Seasonal",
            "title":       "Diwali Season Approaching",
            "description": "Retail demand typically rises 30–40% in Oct–Nov. Review inventory now.",
            "urgency":     "High",
        })
    if month in (3, 4):
        opportunities.append({
            "type":        "Seasonal",
            "title":       "Financial Year End",
            "description": "B2B buyers often clear budgets in March. Good time for promotions.",
            "urgency":     "Medium",
        })
    if month in (6, 7):
        opportunities.append({
            "type":        "Seasonal",
            "title":       "Monsoon Season",
            "description": "Seasonal dip for many retail/food businesses. Plan for lower revenue.",
            "urgency":     "Low",
        })

    # Stage-specific
    if lifecycle_stage in ("Launch", "Validation"):
        opportunities.append({
            "type":        "Policy",
            "title":       "MSME Startup Subsidy",
            "description": "New businesses may qualify for government MSME support schemes.",
            "urgency":     "Medium",
        })
    if lifecycle_stage in ("Growth", "Scale"):
        opportunities.append({
            "type":        "Expansion",
            "title":       "Growth Phase — Consider Geographic Expansion",
            "description": "Your stage suggests readiness to add a second location or online channel.",
            "urgency":     "Low",
        })

    return opportunities
