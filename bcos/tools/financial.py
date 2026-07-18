"""
BCOS Tools — Financial KPI, Health, Risk, Scorecard, Benchmark
==============================================================
Pure math engines. No AI. Fast and deterministic.
"""

# ── Industry Benchmarks ───────────────────────────────────────────────────────

BENCHMARKS = {
    "Retail":          {"avg_margin": 20, "good_health": 70, "low_risk_margin": 18},
    "Restaurant":      {"avg_margin": 15, "good_health": 65, "low_risk_margin": 12},
    "Healthcare":      {"avg_margin": 25, "good_health": 75, "low_risk_margin": 20},
    "Manufacturing":   {"avg_margin": 18, "good_health": 70, "low_risk_margin": 15},
    "IT Services":     {"avg_margin": 30, "good_health": 80, "low_risk_margin": 25},
    "Education":       {"avg_margin": 22, "good_health": 72, "low_risk_margin": 18},
    "Construction":    {"avg_margin": 12, "good_health": 60, "low_risk_margin": 10},
    "Agriculture":     {"avg_margin": 10, "good_health": 55, "low_risk_margin": 8},
    "Ecommerce":       {"avg_margin": 16, "good_health": 68, "low_risk_margin": 12},
    "General":         {"avg_margin": 20, "good_health": 70, "low_risk_margin": 15},
}


# ── Financial KPI ─────────────────────────────────────────────────────────────

def calculate_kpis(revenue: float, expenses: float) -> dict:
    """Core financial KPIs from revenue and expenses."""
    profit = revenue - expenses
    margin = round((profit / revenue) * 100, 2) if revenue > 0 else 0.0
    expense_ratio = round((expenses / revenue) * 100, 2) if revenue > 0 else 0.0
    health = calculate_health_score(revenue, expenses, profit)
    risk   = analyze_risk(margin)
    return {
        "revenue":       revenue,
        "expenses":      expenses,
        "profit":        profit,
        "margin":        margin,
        "expense_ratio": expense_ratio,
        "health_score":  health,
        "risk_level":    risk["level"],
        "risk_score":    risk["score"],
    }


def calculate_health_score(revenue: float, expenses: float, profit: float) -> int:
    """0–100 health score from financial metrics."""
    if revenue <= 0:
        return 0
    score = 50
    margin = (profit / revenue) * 100
    if margin >= 25:
        score += 30
    elif margin >= 15:
        score += 20
    elif margin >= 5:
        score += 10
    elif margin < 0:
        score -= 20

    expense_ratio = (expenses / revenue) * 100
    if expense_ratio < 60:
        score += 20
    elif expense_ratio < 75:
        score += 10
    elif expense_ratio > 95:
        score -= 20
    elif expense_ratio > 85:
        score -= 10

    return max(0, min(100, score))


def analyze_risk(margin: float) -> dict:
    """Low / Medium / High risk from margin %."""
    if margin >= 20:
        return {"level": "Low",    "score": 25,  "message": "Comfortable margins — low financial risk."}
    elif margin >= 10:
        return {"level": "Medium", "score": 55,  "message": "Moderate margins — manageable risk."}
    elif margin >= 0:
        return {"level": "High",   "score": 80,  "message": "Thin margins — business is vulnerable."}
    else:
        return {"level": "Critical","score": 95,  "message": "Negative margin — urgent action needed."}


def get_benchmark(industry: str) -> dict:
    """Return industry benchmark values."""
    bench = BENCHMARKS.get(industry, BENCHMARKS["General"])
    return {
        "industry":        industry,
        "avg_margin":      bench["avg_margin"],
        "good_health":     bench["good_health"],
        "low_risk_margin": bench["low_risk_margin"],
    }


def compare_to_benchmark(margin: float, health: float, industry: str) -> dict:
    """Compare business metrics to industry benchmark."""
    bench = get_benchmark(industry)
    return {
        "industry":           industry,
        "your_margin":        margin,
        "industry_avg_margin":bench["avg_margin"],
        "margin_vs_industry": round(margin - bench["avg_margin"], 2),
        "your_health":        health,
        "industry_good_health":bench["good_health"],
        "health_vs_industry": round(health - bench["good_health"], 2),
        "verdict": (
            "Above industry average" if margin >= bench["avg_margin"]
            else "Below industry average"
        ),
    }


# ── Scorecard ─────────────────────────────────────────────────────────────────

def generate_scorecard(revenue: float, expenses: float, margin: float,
                        health: int, risk: str, industry: str) -> dict:
    """Generate Strengths, Weaknesses, and Priority actions."""
    strengths  = []
    weaknesses = []
    priorities = []
    bench      = get_benchmark(industry)

    if margin >= bench["avg_margin"]:
        strengths.append(f"Margin ({margin:.1f}%) is above the industry average ({bench['avg_margin']}%)")
    else:
        weaknesses.append(f"Margin ({margin:.1f}%) is below the industry average ({bench['avg_margin']}%)")
        priorities.append("Priority: Close the margin gap — review pricing and cost structure")

    expense_ratio = (expenses / revenue * 100) if revenue > 0 else 0
    if expense_ratio < 70:
        strengths.append(f"Expense ratio ({expense_ratio:.1f}%) is well controlled")
    elif expense_ratio > 85:
        weaknesses.append(f"Expense ratio ({expense_ratio:.1f}%) is dangerously high")
        priorities.append("Priority: Cut expenses — identify top 3 cost drivers immediately")

    if health >= 70:
        strengths.append(f"Business health score ({health}/100) is solid")
    elif health < 50:
        weaknesses.append(f"Business health score ({health}/100) needs urgent attention")
        priorities.append("Priority: Stabilise business health before any expansion")

    if risk == "Low":
        strengths.append("Risk level is low — good foundation for growth")
    elif risk in ("High", "Critical"):
        weaknesses.append(f"Risk level is {risk} — needs immediate attention")
        priorities.append("Priority: Reduce financial risk before taking on new commitments")

    return {
        "strengths":   strengths  or ["Business is operational"],
        "weaknesses":  weaknesses or ["No critical weaknesses detected"],
        "priorities":  priorities or ["Maintain current performance"],
    }


# ── Alerts ────────────────────────────────────────────────────────────────────

def generate_alerts(margin: float, expense_ratio: float, health: int) -> list:
    """Rule-based financial alerts."""
    alerts = []
    if margin < 10:
        alerts.append({"level": "🔴 Critical", "message": f"Margin is {margin:.1f}% — below safe threshold of 10%"})
    elif margin < 15:
        alerts.append({"level": "🟡 Warning",  "message": f"Margin is {margin:.1f}% — approaching risk zone"})
    if expense_ratio > 85:
        alerts.append({"level": "🔴 Critical", "message": f"Expense ratio is {expense_ratio:.1f}% — governance threshold is 85%"})
    elif expense_ratio > 75:
        alerts.append({"level": "🟡 Warning",  "message": f"Expense ratio is {expense_ratio:.1f}% — rising costs detected"})
    if health < 40:
        alerts.append({"level": "🔴 Critical", "message": f"Health score is {health}/100 — business in serious distress"})
    elif health < 60:
        alerts.append({"level": "🟡 Warning",  "message": f"Health score is {health}/100 — needs attention"})
    return alerts


# ── Break-Even Engine ─────────────────────────────────────────────────────────

def calculate_breakeven(revenue: float, expenses: float, fixed_costs: float = None,
                        variable_cost_ratio: float = None) -> dict:
    """
    Calculate break-even metrics.
    
    If fixed_costs and variable_cost_ratio not provided, estimates from revenue/expenses:
    - Assumes 40% of expenses are fixed, 60% variable (adjustable by industry)
    """
    if fixed_costs is None:
        fixed_costs = expenses * 0.40  # 40% of expenses are fixed
    if variable_cost_ratio is None:
        variable_cost_ratio = (expenses * 0.60) / max(revenue, 1)  # variable cost per ₹ revenue

    contribution_margin_ratio = 1 - variable_cost_ratio
    if contribution_margin_ratio <= 0:
        return {
            "break_even_revenue":    None,
            "break_even_units":      None,
            "current_vs_breakeven":  None,
            "months_to_breakeven":   None,
            "safety_margin_pct":     0,
            "verdict":               "Business is in a loss position. Break-even is not calculable.",
        }

    bep_revenue = fixed_costs / contribution_margin_ratio
    gap_to_bep  = revenue - bep_revenue
    safety_margin_pct = round((gap_to_bep / max(bep_revenue, 1)) * 100, 1)

    # Months to reach break-even from zero (at current trajectory)
    monthly_growth = 0.005  # 0.5% per month default
    months_to_bep  = None
    if revenue < bep_revenue:
        # How many months at 0.5% growth does it take to reach BEP?
        rev = revenue
        for m in range(1, 61):
            rev *= (1 + monthly_growth)
            if rev >= bep_revenue:
                months_to_bep = m
                break

    return {
        "break_even_revenue":    round(bep_revenue, 0),
        "current_revenue":       round(revenue, 0),
        "gap_to_breakeven":      round(gap_to_bep, 0),
        "safety_margin_pct":     safety_margin_pct,
        "months_to_breakeven":   months_to_bep,
        "fixed_costs_estimate":  round(fixed_costs, 0),
        "contribution_margin_ratio": round(contribution_margin_ratio * 100, 1),
        "verdict": (
            f"Break-Even Revenue: ₹{bep_revenue:,.0f}/month. "
            + (f"You are ₹{gap_to_bep:,.0f} ABOVE break-even — solid safety margin of {safety_margin_pct:.1f}%." if gap_to_bep >= 0
               else f"You are ₹{abs(gap_to_bep):,.0f} BELOW break-even — estimated {months_to_bep or 'N/A'} months to reach it.")
        ),
    }


# ── Working Capital Engine ────────────────────────────────────────────────────

def calculate_working_capital(
    revenue: float,
    cogs: float = None,
    accounts_receivable_days: int = 30,
    inventory_days: int = 45,
    accounts_payable_days: int = 30,
) -> dict:
    """
    Calculate working capital metrics:
    - DSO (Days Sales Outstanding)
    - DIO (Days Inventory Outstanding)
    - DPO (Days Payable Outstanding)
    - CCC (Cash Conversion Cycle = DSO + DIO - DPO)
    """
    if cogs is None:
        cogs = revenue * 0.65  # Estimate COGS as 65% of revenue

    # Standard formulas (annualised)
    dso = accounts_receivable_days
    dio = inventory_days
    dpo = accounts_payable_days
    ccc = dso + dio - dpo

    # Cash impact: how much cash is locked in the cycle
    daily_revenue = revenue / 30
    cash_locked   = round(ccc * daily_revenue, 0) if ccc > 0 else 0

    # Improvement potential: reduce DSO by 10 days
    dso_improvement_cash = round(10 * daily_revenue, 0)

    return {
        "dso_days":              dso,
        "dio_days":              dio,
        "dpo_days":              dpo,
        "cash_conversion_cycle": ccc,
        "cash_locked_in_cycle":  cash_locked,
        "dso_10day_improvement": dso_improvement_cash,
        "verdict": (
            f"Cash Conversion Cycle: {ccc} days. "
            f"₹{cash_locked:,.0f} is currently tied up in the working capital cycle. "
            f"Reducing DSO by 10 days would free ₹{dso_improvement_cash:,.0f} in cash immediately."
        ),
    }

