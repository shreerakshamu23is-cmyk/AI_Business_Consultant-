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
    elif expense_ratio > 85:
        score -= 10
    elif expense_ratio > 95:
        score -= 20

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
