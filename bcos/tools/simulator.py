"""
BCOS What-If Simulator
======================
Pure math engine for scenario simulation.
No AI involved — fast and deterministic.
"""


def simulate(
    revenue: float,
    expenses: float,
    price_change_pct: float = 0,
    expense_reduction_pct: float = 0,
    new_employees: int = 0,
    salary_per_employee: float = 25000,
    loan_amount: float = 0,
    loan_interest_pct: float = 12,
    inventory_cost: float = 0,
    marketing_budget: float = 0,
    sales_growth_pct: float = 0,
) -> dict:
    """
    Simulate a business scenario and return projected financials.

    All percentage inputs are in % (e.g., 10 means 10%, not 0.10).
    Returns a dict with projected metrics and net impact vs. baseline.
    """
    # Baseline
    base_profit = revenue - expenses
    base_margin = (base_profit / revenue * 100) if revenue > 0 else 0

    # Apply changes
    adj_revenue  = revenue * (1 + price_change_pct / 100)
    adj_revenue  = adj_revenue * (1 + sales_growth_pct / 100)

    adj_expenses = expenses * (1 - expense_reduction_pct / 100)
    adj_expenses += new_employees * salary_per_employee
    adj_expenses += inventory_cost
    adj_expenses += marketing_budget

    # Loan cost (monthly interest)
    monthly_interest = (loan_amount * loan_interest_pct / 100) / 12
    adj_expenses += monthly_interest

    adj_profit = adj_revenue - adj_expenses
    adj_margin = (adj_profit / adj_revenue * 100) if adj_revenue > 0 else 0
    adj_expense_ratio = (adj_expenses / adj_revenue * 100) if adj_revenue > 0 else 0

    return {
        "scenario": {
            "price_change_pct":      price_change_pct,
            "expense_reduction_pct": expense_reduction_pct,
            "new_employees":         new_employees,
            "loan_amount":           loan_amount,
            "loan_interest_pct":     loan_interest_pct,
            "inventory_cost":        inventory_cost,
            "marketing_budget":      marketing_budget,
            "sales_growth_pct":      sales_growth_pct,
        },
        "projected": {
            "revenue":       round(adj_revenue, 2),
            "expenses":      round(adj_expenses, 2),
            "profit":        round(adj_profit, 2),
            "margin":        round(adj_margin, 2),
            "expense_ratio": round(adj_expense_ratio, 2),
        },
        "baseline": {
            "revenue":  revenue,
            "expenses": expenses,
            "profit":   base_profit,
            "margin":   round(base_margin, 2),
        },
        "net_impact": {
            "profit_change":  round(adj_profit - base_profit, 2),
            "margin_change":  round(adj_margin - base_margin, 2),
            "leads_to_loss":  adj_profit < 0,
        },
    }


def simulate_loan(revenue: float, expenses: float,
                   loan: float, interest_pct: float) -> dict:
    """Quick helper: simulate a loan scenario."""
    return simulate(revenue, expenses, loan_amount=loan, loan_interest_pct=interest_pct)


def simulate_price_hike(revenue: float, expenses: float, pct: float) -> dict:
    """Quick helper: simulate a price increase."""
    return simulate(revenue, expenses, price_change_pct=pct)


def simulate_cost_cut(revenue: float, expenses: float, pct: float) -> dict:
    """Quick helper: simulate an expense reduction."""
    return simulate(revenue, expenses, expense_reduction_pct=pct)
