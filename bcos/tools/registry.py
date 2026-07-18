"""
BCOS Tool Registry
==================
Gemma never calls tools directly. It queries this registry first.
The registry selects tools based on the hypothesis domain.
"""

from typing import List, Dict

# ── Tool Definitions ──────────────────────────────────────────────────────────

TOOL_REGISTRY: Dict[str, dict] = {
    "financial_kpi": {
        "description": "Calculates Revenue, Profit, Margin, Health Score, and Risk Level",
        "inputs":      ["revenue", "expenses"],
        "outputs":     ["profit", "margin", "health_score", "risk"],
        "confidence":  1.0,
        "cost":        "low",
        "domain":      ["CFO"],
    },
    "what_if_simulator": {
        "description": "Simulates business outcome under a scenario (price change, loan, hiring, etc.)",
        "inputs":      ["revenue", "expenses", "price_change", "expense_reduction", "loan", "interest"],
        "outputs":     ["simulated_profit", "simulated_margin", "net_impact"],
        "confidence":  0.90,
        "cost":        "low",
        "domain":      ["CFO", "COO"],
    },
    "forecast_engine": {
        "description": "6-month revenue and expense forecast using linear trend analysis",
        "inputs":      ["monthly_history"],
        "outputs":     ["forecast_6m", "trend_direction"],
        "confidence":  0.82,
        "cost":        "low",
        "domain":      ["CFO", "CMO"],
    },
    "benchmark_engine": {
        "description": "Compares business KPIs to industry averages",
        "inputs":      ["industry", "margin", "health_score"],
        "outputs":     ["benchmark_report", "vs_industry"],
        "confidence":  0.88,
        "cost":        "low",
        "domain":      ["CMO", "CFO"],
    },
    "scorecard_engine": {
        "description": "Generates Strengths, Weaknesses, and Priority actions",
        "inputs":      ["revenue", "expenses", "margin", "health_score", "risk"],
        "outputs":     ["strengths", "weaknesses", "priorities"],
        "confidence":  0.85,
        "cost":        "low",
        "domain":      ["COO", "CFO"],
    },
    "opportunity_engine": {
        "description": "Scans for market opportunities, festivals, subsidies",
        "inputs":      ["industry", "lifecycle_stage", "month"],
        "outputs":     ["opportunities"],
        "confidence":  0.70,
        "cost":        "medium",
        "domain":      ["CMO"],
    },
    "health_engine": {
        "description": "Calculates a 0-100 health score from financial metrics",
        "inputs":      ["revenue", "expenses", "profit"],
        "outputs":     ["health_score"],
        "confidence":  1.0,
        "cost":        "low",
        "domain":      ["CFO"],
    },
    "risk_engine": {
        "description": "Assesses Low / Medium / High risk from margin",
        "inputs":      ["margin"],
        "outputs":     ["risk_level", "risk_score"],
        "confidence":  1.0,
        "cost":        "low",
        "domain":      ["CFO"],
    },
}


def list_tools() -> List[dict]:
    """Return a list of all tools (name + description) for Gemma to read."""
    return [{"name": k, "description": v["description"]} for k, v in TOOL_REGISTRY.items()]


def get_tool(name: str) -> dict:
    """Return full spec for a tool by name."""
    return TOOL_REGISTRY.get(name, {})


def select_tools_for_hypothesis(domain: str) -> List[str]:
    """
    Given a hypothesis domain (CFO / CMO / COO),
    return names of all tools relevant to that domain.
    """
    return [
        name for name, spec in TOOL_REGISTRY.items()
        if domain in spec.get("domain", [])
    ]


def select_tools_for_question(question: str) -> List[str]:
    """Keyword-based tool selection from the owner's question."""
    kw_map = {
        "loan":       ["financial_kpi", "what_if_simulator", "risk_engine"],
        "price":      ["what_if_simulator", "benchmark_engine", "scorecard_engine"],
        "hire":       ["what_if_simulator", "financial_kpi"],
        "expand":     ["what_if_simulator", "forecast_engine", "opportunity_engine"],
        "forecast":   ["forecast_engine", "financial_kpi"],
        "margin":     ["financial_kpi", "benchmark_engine", "scorecard_engine"],
        "expense":    ["financial_kpi", "scorecard_engine", "what_if_simulator"],
        "stock":      ["what_if_simulator", "financial_kpi"],
        "benchmark":  ["benchmark_engine"],
        "risk":       ["risk_engine", "financial_kpi"],
    }
    selected = set()
    q = question.lower()
    for kw, tools in kw_map.items():
        if kw in q:
            selected.update(tools)
    if not selected:
        selected = {"financial_kpi", "benchmark_engine", "scorecard_engine"}
    return list(selected)
