"""
BCOS — OR-Tools Resource Optimizer
=====================================
Uses Google OR-Tools (linear programming) to find the optimal allocation
of budget across business levers: marketing, hiring, inventory, equipment.

If OR-Tools is not installed, falls back to a rule-based heuristic.
"""

import logging

logger = logging.getLogger("bcos.optimizer")


def run_budget_optimizer(
    total_budget: float,
    revenue: float,
    expenses: float,
    industry: str = "Retail",
    operating_mode: str = "Normal",
) -> dict:
    """
    Given a total budget, find the optimal allocation across business levers
    to maximize expected profit improvement.

    Uses OR-Tools GLOP (linear programming) when available.
    Falls back to heuristic rules if OR-Tools not installed.
    """
    try:
        return _ortools_optimize(total_budget, revenue, expenses, industry, operating_mode)
    except ImportError:
        logger.warning("[Optimizer] OR-Tools not installed. Using heuristic fallback.")
        return _heuristic_optimize(total_budget, revenue, expenses, industry, operating_mode)
    except Exception as e:
        logger.error("[Optimizer] Failed: %s. Using heuristic fallback.", e)
        return _heuristic_optimize(total_budget, revenue, expenses, industry, operating_mode)


def _ortools_optimize(total_budget, revenue, expenses, industry, operating_mode) -> dict:
    """OR-Tools linear programming optimizer."""
    from ortools.linear_solver import pywraplp

    solver = pywraplp.Solver.CreateSolver("GLOP")
    if not solver:
        raise RuntimeError("GLOP solver unavailable")

    # Decision variables: allocation to each lever (₹)
    marketing = solver.NumVar(0, total_budget, "marketing")
    hiring    = solver.NumVar(0, total_budget, "hiring")
    inventory = solver.NumVar(0, total_budget, "inventory")
    equipment = solver.NumVar(0, total_budget, "equipment")

    # Constraint: total budget
    solver.Add(marketing + hiring + inventory + equipment <= total_budget)

    # Revenue return coefficients (ROI per ₹ invested — industry tuned)
    roi = _get_roi_coefficients(industry, operating_mode)

    # Objective: maximize expected revenue increase
    solver.Maximize(
        marketing * roi["marketing"] +
        hiring    * roi["hiring"]    +
        inventory * roi["inventory"] +
        equipment * roi["equipment"]
    )

    status = solver.Solve()

    if status == pywraplp.Solver.OPTIMAL:
        alloc = {
            "marketing": round(marketing.solution_value()),
            "hiring":    round(hiring.solution_value()),
            "inventory": round(inventory.solution_value()),
            "equipment": round(equipment.solution_value()),
        }
        expected_revenue_gain = sum(
            alloc[k] * roi[k] for k in alloc
        )
        margin_improvement = round(expected_revenue_gain / max(revenue, 1) * 100, 2)

        return _format_result(alloc, total_budget, expected_revenue_gain, margin_improvement, "OR-Tools GLOP")
    else:
        raise RuntimeError("OR-Tools could not find an optimal solution")


def _get_roi_coefficients(industry: str, operating_mode: str) -> dict:
    """Industry + mode-tuned ROI per ₹ invested."""
    base = {
        "Retail":        {"marketing": 2.1, "hiring": 1.4, "inventory": 1.8, "equipment": 1.2},
        "Restaurant":    {"marketing": 1.8, "hiring": 1.6, "inventory": 2.2, "equipment": 1.5},
        "Healthcare":    {"marketing": 1.5, "hiring": 2.0, "inventory": 1.3, "equipment": 2.1},
        "Manufacturing": {"marketing": 1.3, "hiring": 1.5, "inventory": 2.0, "equipment": 2.3},
        "IT Services":   {"marketing": 2.5, "hiring": 2.8, "inventory": 0.5, "equipment": 1.2},
        "Education":     {"marketing": 2.0, "hiring": 2.2, "inventory": 0.8, "equipment": 1.0},
    }
    coefficients = base.get(industry, {"marketing": 2.0, "hiring": 1.6, "inventory": 1.6, "equipment": 1.4})

    # In emergency mode, suppress hiring and equipment — preserve cash
    if operating_mode == "Emergency":
        coefficients["hiring"]    *= 0.3
        coefficients["equipment"] *= 0.2
    elif operating_mode == "Growth":
        coefficients["marketing"] *= 1.3
        coefficients["hiring"]    *= 1.2

    return coefficients


def _heuristic_optimize(total_budget, revenue, expenses, industry, operating_mode) -> dict:
    """Rule-based fallback when OR-Tools is unavailable."""
    if operating_mode == "Emergency":
        weights = {"marketing": 0.10, "hiring": 0.05, "inventory": 0.60, "equipment": 0.25}
    elif operating_mode == "Growth":
        weights = {"marketing": 0.40, "hiring": 0.30, "inventory": 0.20, "equipment": 0.10}
    elif industry == "IT Services":
        weights = {"marketing": 0.40, "hiring": 0.40, "inventory": 0.05, "equipment": 0.15}
    else:
        weights = {"marketing": 0.30, "hiring": 0.25, "inventory": 0.30, "equipment": 0.15}

    alloc = {k: round(total_budget * v) for k, v in weights.items()}

    # Simple heuristic: assume 15% improvement on allocated budget
    roi       = _get_roi_coefficients(industry, operating_mode)
    expected  = sum(alloc[k] * roi[k] for k in alloc)
    margin_imp = round(expected / max(revenue, 1) * 100, 2)

    return _format_result(alloc, total_budget, expected, margin_imp, "Heuristic")


def _format_result(alloc, total_budget, expected_gain, margin_improvement, method) -> dict:
    top_lever = max(alloc, key=alloc.get)
    return {
        "method":               method,
        "total_budget":         total_budget,
        "allocation":           alloc,
        "expected_revenue_gain":round(expected_gain, 0),
        "margin_improvement":   margin_improvement,
        "top_lever":            top_lever,
        "recommendation": (
            f"Optimal allocation: Invest ₹{alloc['marketing']:,.0f} in Marketing, "
            f"₹{alloc['hiring']:,.0f} in Hiring, ₹{alloc['inventory']:,.0f} in Inventory, "
            f"₹{alloc['equipment']:,.0f} in Equipment. "
            f"Expected revenue gain: ₹{expected_gain:,.0f} (margin +{margin_improvement}%). "
            f"Top lever: {top_lever.title()}."
        ),
    }
