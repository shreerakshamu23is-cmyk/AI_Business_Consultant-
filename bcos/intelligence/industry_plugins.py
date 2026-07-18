"""
BCOS — Industry Plugin System
================================
Loads specialized rule configurations, KPI thresholds, and
operating guidelines per industry. Makes BCOS industry-aware.

Each plugin overrides generic defaults with sector-specific intelligence.
"""

from typing import Dict


# ── Industry Plugin Registry ──────────────────────────────────────────────────

INDUSTRY_PLUGINS = {

    "Retail": {
        "name":              "Retail Intelligence Plugin",
        "version":           "1.0",
        "kpi_thresholds": {
            "healthy_margin":   18.0,
            "critical_margin":  8.0,
            "healthy_expense_ratio": 72.0,
            "critical_expense_ratio": 88.0,
        },
        "key_metrics":       ["Inventory Turnover", "Gross Margin", "Same-Store Sales Growth", "Customer Retention"],
        "seasonal_peaks":    ["October–November (Diwali)", "February (Valentine's)", "July–August (Back to School)"],
        "cost_drivers":      ["COGS", "Rent", "Staff", "Marketing", "Shrinkage/Theft"],
        "growth_levers":     ["Private label products", "Loyalty program", "B2B/bulk orders", "Online channel"],
        "red_flags":         ["Inventory buildup", "Rising shrinkage", "Declining footfall", "Competitor price undercut"],
        "cfo_priority":      "Monitor inventory turnover. Stock sitting >60 days is cash tied up.",
        "cmo_priority":      "Focus on repeat purchase rate. Acquiring new customers costs 5x more than retaining existing.",
        "coo_priority":      "Optimise store layout for conversion. Every sq.ft. should earn its rent.",
    },

    "Restaurant": {
        "name":              "Restaurant Intelligence Plugin",
        "version":           "1.0",
        "kpi_thresholds": {
            "healthy_margin":   15.0,
            "critical_margin":  5.0,
            "healthy_expense_ratio": 75.0,
            "critical_expense_ratio": 90.0,
        },
        "key_metrics":       ["Food Cost %", "Labour Cost %", "Table Turnover Rate", "Average Ticket Size"],
        "seasonal_peaks":    ["December–January (winter/festivals)", "February (Valentine's)", "June–July (Monsoon slowdown)"],
        "cost_drivers":      ["Food cost (25-35% of revenue)", "Labour (25-35%)", "Rent (10-15%)", "Platform commissions"],
        "growth_levers":     ["Catering/bulk orders", "Meal subscriptions", "Cloud kitchen expansion", "Premium beverages"],
        "red_flags":         ["Food cost > 38%", "Labour cost > 38%", "Table turnover < 2x/day", "High Zomato/Swiggy dependency"],
        "cfo_priority":      "Track food cost % weekly. A 2% reduction in food cost is worth more than 10% revenue growth.",
        "cmo_priority":      "Build direct ordering channel. Platform commissions (18-28%) are destroying your margin.",
        "coo_priority":      "Optimise kitchen prep to reduce wait time. Every extra table turn = direct revenue.",
    },

    "Healthcare": {
        "name":              "Healthcare Intelligence Plugin",
        "version":           "1.0",
        "kpi_thresholds": {
            "healthy_margin":   22.0,
            "critical_margin":  10.0,
            "healthy_expense_ratio": 70.0,
            "critical_expense_ratio": 85.0,
        },
        "key_metrics":       ["Revenue per Consultation", "Bed Occupancy Rate", "Doctor Utilisation", "Patient Return Rate"],
        "seasonal_peaks":    ["October–March (respiratory season)", "June (monsoon diseases)", "Year-round (chronic conditions)"],
        "cost_drivers":      ["Doctor salaries", "Medical consumables", "Equipment depreciation", "Regulatory compliance"],
        "growth_levers":     ["Corporate tie-ups", "Preventive health packages", "Telemedicine", "Diagnostic services"],
        "red_flags":         ["Low doctor utilisation (<70%)", "High no-show rate", "Equipment idle time", "Regulatory non-compliance"],
        "cfo_priority":      "Track revenue per doctor per day. Idle doctor capacity = direct margin loss.",
        "cmo_priority":      "Corporate tie-ups provide bulk guaranteed revenue — target 20% of revenue from corporate.",
        "coo_priority":      "Reduce patient wait time. NPS is the #1 driver of referrals in healthcare.",
    },

    "Manufacturing": {
        "name":              "Manufacturing Intelligence Plugin",
        "version":           "1.0",
        "kpi_thresholds": {
            "healthy_margin":   16.0,
            "critical_margin":  6.0,
            "healthy_expense_ratio": 76.0,
            "critical_expense_ratio": 90.0,
        },
        "key_metrics":       ["OEE (Overall Equipment Effectiveness)", "Defect Rate", "Inventory Turnover", "Capacity Utilisation"],
        "seasonal_peaks":    ["Pre-festive (Aug–Sep)", "Q4 government spending (Jan–Mar)", "Post-monsoon ramp-up"],
        "cost_drivers":      ["Raw material (40-60%)", "Labour (15-25%)", "Energy", "Equipment maintenance"],
        "growth_levers":     ["PLI scheme incentives", "Export markets", "Premium product line", "Contract manufacturing"],
        "red_flags":         ["Capacity < 70%", "Rising defect rate", "Raw material price spike", "Energy cost increase"],
        "cfo_priority":      "Monitor raw material cost as % of revenue weekly. Hedge where possible.",
        "cmo_priority":      "Export markets offer 15-30% premium over domestic. Prioritise quality certifications.",
        "coo_priority":      "OEE below 75% is industry red flag. Every 1% improvement = direct margin gain.",
    },

    "IT Services": {
        "name":              "IT Services Intelligence Plugin",
        "version":           "1.0",
        "kpi_thresholds": {
            "healthy_margin":   28.0,
            "critical_margin":  12.0,
            "healthy_expense_ratio": 65.0,
            "critical_expense_ratio": 82.0,
        },
        "key_metrics":       ["Revenue per Employee", "Billable Utilisation", "Client Retention Rate", "Project Margin"],
        "seasonal_peaks":    ["Q1 (Jan–Mar budget releases)", "Q3 (Oct–Dec year-end spending)"],
        "cost_drivers":      ["Salaries (50-70%)", "Attrition cost", "Cloud/infra", "Sales & marketing"],
        "growth_levers":     ["Retainer/recurring contracts", "Gen AI capabilities", "Niche domain specialisation", "Product-ification"],
        "red_flags":         ["Billable utilisation < 75%", "Single-client dependency > 40%", "Attrition > 20%", "Scope creep"],
        "cfo_priority":      "Revenue per employee should be ₹8L+/month. Below this = either underpriced or underutilised.",
        "cmo_priority":      "One retainer client is worth 3 project clients. Prioritise converting project clients to retainers.",
        "coo_priority":      "Billable utilisation below 75% means you are paying people to be idle. Restructure project pipeline.",
    },

    "Education": {
        "name":              "Education Intelligence Plugin",
        "version":           "1.0",
        "kpi_thresholds": {
            "healthy_margin":   20.0,
            "critical_margin":  8.0,
            "healthy_expense_ratio": 72.0,
            "critical_expense_ratio": 86.0,
        },
        "key_metrics":       ["Student Retention Rate", "Revenue per Student", "Teacher Utilisation", "Course Completion Rate"],
        "seasonal_peaks":    ["April–June (admissions season)", "October–November (competitive exam prep)", "January (new batch)"],
        "cost_drivers":      ["Teacher salaries", "Content creation", "Marketing", "Technology/LMS"],
        "growth_levers":     ["Corporate B2B training", "Online/hybrid model", "Certification programs", "Vernacular content"],
        "red_flags":         ["High dropout rate", "Low course completion", "Single-cohort dependency", "No online presence"],
        "cfo_priority":      "Batch fill rate below 80% means fixed costs are being spread over too few students.",
        "cmo_priority":      "Alumni referrals are your cheapest customer acquisition. Build a structured referral program.",
        "coo_priority":      "Course completion rate is your NPS proxy. Below 70% = content or delivery problem.",
    },
}

# Default plugin for unknown industries
DEFAULT_PLUGIN = {
    "name":              "General Business Plugin",
    "version":           "1.0",
    "kpi_thresholds": {
        "healthy_margin":   20.0,
        "critical_margin":  8.0,
        "healthy_expense_ratio": 75.0,
        "critical_expense_ratio": 88.0,
    },
    "key_metrics":       ["Revenue Growth", "Profit Margin", "Cash Flow", "Customer Retention"],
    "seasonal_peaks":    ["Q4 (Oct–Dec)", "Festival season"],
    "cost_drivers":      ["Operations", "Staff", "Marketing", "Overheads"],
    "growth_levers":     ["Customer retention", "Pricing optimisation", "New channel", "Cost reduction"],
    "red_flags":         ["Declining margin", "Cash runway < 3 months", "High expense ratio"],
    "cfo_priority":      "Monitor cash runway and margin weekly.",
    "cmo_priority":      "Focus on customer retention before acquisition.",
    "coo_priority":      "Identify top 3 operational bottlenecks.",
}


def load_industry_plugin(industry: str) -> Dict:
    """Load the industry plugin for the given industry."""
    return INDUSTRY_PLUGINS.get(industry, DEFAULT_PLUGIN)


def get_industry_kpi_thresholds(industry: str) -> Dict:
    """Return KPI thresholds for the given industry."""
    plugin = load_industry_plugin(industry)
    return plugin.get("kpi_thresholds", DEFAULT_PLUGIN["kpi_thresholds"])


def get_industry_insights(industry: str, margin: float, expense_ratio: float) -> Dict:
    """
    Generate industry-specific insights based on current KPIs.
    Returns CFO/CMO/COO priorities and red flag alerts.
    """
    plugin     = load_industry_plugin(industry)
    thresholds = plugin["kpi_thresholds"]

    red_flags_triggered = []
    if margin < thresholds["critical_margin"]:
        red_flags_triggered.append(f"Margin {margin:.1f}% is CRITICAL for {industry} (threshold: {thresholds['critical_margin']}%)")
    if expense_ratio > thresholds["critical_expense_ratio"]:
        red_flags_triggered.append(f"Expense ratio {expense_ratio:.1f}% is CRITICAL for {industry} (threshold: {thresholds['critical_expense_ratio']}%)")

    performance_vs_industry = "above" if margin >= thresholds["healthy_margin"] else "below"

    return {
        "plugin_name":           plugin["name"],
        "industry":              industry,
        "performance_vs_healthy":performance_vs_industry,
        "red_flags_triggered":   red_flags_triggered,
        "cfo_priority":          plugin["cfo_priority"],
        "cmo_priority":          plugin["cmo_priority"],
        "coo_priority":          plugin["coo_priority"],
        "key_metrics_to_watch":  plugin["key_metrics"],
        "seasonal_peaks":        plugin["seasonal_peaks"],
        "growth_levers":         plugin["growth_levers"],
        "insight": (
            f"[{plugin['name']}] Your margin ({margin:.1f}%) is {performance_vs_industry} the healthy threshold "
            f"for {industry} ({thresholds['healthy_margin']}%). "
            + (f"⚠️ Red flags: {'; '.join(red_flags_triggered)}." if red_flags_triggered else "No critical red flags.")
        ),
    }
