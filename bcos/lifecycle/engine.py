"""
BCOS Lifecycle & DNA Engine
===========================
Determines the business operating mode and lifecycle stage based on financials.
"""

def determine_mode(cash_months_remaining: float, margin: float, target_margin: float) -> str:
    """Determine Operating Mode (Normal, Emergency, Growth, Recovery)"""
    if cash_months_remaining > 0 and cash_months_remaining < 3:
        return "Emergency"
    if margin < 0:
        return "Recovery"
    if margin > target_margin and margin > 15:
        return "Growth"
    return "Normal"

def determine_stage(revenue: float, months_in_business: int) -> str:
    """Determine Business Lifecycle Stage"""
    if revenue == 0 or months_in_business < 12:
        return "Launch"
    if revenue < 500000:
        return "Operations"
    return "Scale"
