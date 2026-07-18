"""
BCOS — Competitor Intelligence Module
======================================
Gives the CMO persona real (or pattern-based) competitor signals.
For local/hackathon: uses industry pattern database + keyword simulation.
No external APIs needed — works 100% offline.
"""

import random
import datetime
from typing import Dict, List


# ── Industry Competitor Signals DB ────────────────────────────────────────────

COMPETITOR_SIGNALS = {
    "Retail": [
        "Amazon and Flipkart are running aggressive cashback campaigns this quarter.",
        "D2C brands in retail are undercutting prices by 12–18% via social media.",
        "Quick-commerce (10-min delivery) is capturing urban impulse purchases.",
        "Private label margins in retail are 8-15% higher than branded goods.",
        "Competitor loyalty programs are driving 30% repeat purchase rates.",
    ],
    "Restaurant": [
        "Zomato/Swiggy commission cuts are hurting small restaurant margins by 5–8%.",
        "Cloud kitchens are operating at 60% lower overhead — posing direct threat.",
        "Competitors adding health/vegan menus are capturing premium pricing (15% higher).",
        "QSR chains are expanding tier-2 city presence aggressively.",
        "Menu engineering (removing low-margin items) is driving 10% profit improvement for peers.",
    ],
    "Healthcare": [
        "Telemedicine platforms are reducing first-visit footfall at clinics.",
        "Diagnostic chains are undercutting standalone labs on pricing by 20–30%.",
        "Corporate hospitals are offering EMI health packages to capture middle-income patients.",
        "Wellness/preventive health services are growing at 28% — competitors pivoting.",
        "Health-tech apps are enabling patient self-monitoring, reducing repeat visits.",
    ],
    "Manufacturing": [
        "Chinese imports are undercutting domestic manufacturers by 18–25% on commodity goods.",
        "EV component demand is creating new high-margin opportunities for suppliers.",
        "Competitors investing in automation are reducing per-unit cost by 12%.",
        "Supply chain disruptions are creating premium pricing windows for local producers.",
        "PLI scheme-linked competitors gaining 4–6% cost advantage via government incentives.",
    ],
    "IT Services": [
        "AI-assisted coding tools are reducing project delivery time by 30% for competitors.",
        "Offshore competitors in Vietnam/Eastern Europe are pricing 20–35% lower.",
        "SaaS competitors are shifting from project to recurring revenue — higher valuations.",
        "Gen AI integration is now a baseline client expectation, not a differentiator.",
        "Niche domain specialisation (FinTech, HealthTech) commands 40% pricing premium.",
    ],
    "Education": [
        "EdTech platforms are offering free trials eroding paid enrollment.",
        "Hybrid learning models are reducing physical infrastructure needs for competitors.",
        "Micro-credential certifications are disrupting long-format course revenues.",
        "Vernacular content platforms are penetrating tier-2/3 markets aggressively.",
        "B2B corporate training is growing at 35% — underserved by traditional players.",
    ],
}

DEFAULT_SIGNALS = [
    "Market consolidation is accelerating — smaller players losing to aggregators.",
    "Digital-first competitors are acquiring customers at 40% lower CAC.",
    "Subscription models are being adopted across industries for predictable revenue.",
    "Competitors focusing on customer retention are outperforming acquisition-heavy strategies.",
]


# ── Threat Assessment ─────────────────────────────────────────────────────────

def assess_competitive_threats(industry: str, margin: float, operating_mode: str) -> Dict:
    """
    Assess competitive threats based on industry signals and current business health.
    Returns a structured threat assessment for the CMO persona.
    """
    signals = COMPETITOR_SIGNALS.get(industry, DEFAULT_SIGNALS)
    
    # Pick 3 most relevant signals (randomised for variety each cycle)
    selected = random.sample(signals, min(3, len(signals)))
    
    # Threat level based on margin and mode
    if operating_mode == "Emergency" or margin < 5:
        threat_level = "CRITICAL"
        threat_color = "#f87171"
        summary = "Your competitive position is severely weakened. Competitors may poach your customers while you're under financial stress."
    elif margin < 15 or operating_mode == "Pre-Emergency":
        threat_level = "HIGH"
        threat_color = "#fbbf24"
        summary = "Competitive pressure is significant. You are below industry average margin, making price-based competition dangerous."
    elif margin < 25:
        threat_level = "MODERATE"
        threat_color = "#38bdf8"
        summary = "Competitive position is stable but not strong. Focus on differentiation to defend margin."
    else:
        threat_level = "LOW"
        threat_color = "#34d399"
        summary = "You have a strong margin buffer. This is the time to invest in competitive moats."

    # Opportunity signals
    opportunities = _identify_opportunities(industry, margin)

    return {
        "threat_level":     threat_level,
        "threat_color":     threat_color,
        "summary":          summary,
        "live_signals":     selected,
        "opportunities":    opportunities,
        "cmo_alert": (
            f"🎯 CMO Intelligence: {threat_level} competitive threat in {industry}. "
            f"{summary} Top signal: '{selected[0]}'"
        ),
        "generated_at": datetime.datetime.utcnow().isoformat(),
    }


def _identify_opportunities(industry: str, margin: float) -> List[str]:
    """Identify market opportunities based on competitor analysis."""
    base_opps = {
        "Retail": [
            "Launch private label line to capture 8-15% higher margin",
            "Build loyalty program — top retail brands see 30% repeat rate",
            "Explore B2B/bulk orders to smooth revenue volatility",
        ],
        "Restaurant": [
            "Develop catering/bulk order revenue stream (no platform commission)",
            "Launch subscription meal plan for office clients",
            "Add high-margin beverages/desserts to boost per-ticket value",
        ],
        "Healthcare": [
            "Launch preventive health packages — 28% growth segment",
            "Offer telemedicine follow-ups to reduce no-shows",
            "Partner with corporates for employee wellness programs",
        ],
        "Manufacturing": [
            "Apply for PLI scheme to access government incentives",
            "Develop EV-adjacent component line for high-growth market",
            "Automate one production line to cut per-unit cost 12%",
        ],
        "IT Services": [
            "Package a Gen AI integration service — now baseline client expectation",
            "Develop a niche domain specialisation for 40% pricing premium",
            "Convert 1-2 clients to retainer model for recurring revenue",
        ],
        "Education": [
            "Launch corporate B2B training — 35% growth, underserved segment",
            "Create micro-credential certification for quick revenue",
            "Develop vernacular content for tier-2/3 market penetration",
        ],
    }
    return base_opps.get(industry, [
        "Explore subscription revenue model for predictable cash flow",
        "Invest in customer retention — cheaper than acquisition",
        "Identify one premium segment willing to pay higher prices",
    ])
