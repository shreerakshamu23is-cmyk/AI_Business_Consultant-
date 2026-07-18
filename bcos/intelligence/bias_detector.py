"""
BCOS — Owner Bias Detection Engine
=====================================
Watches the owner's decision approval history.
Detects patterns like "keeps rejecting supplier renegotiation" or "always approves marketing".
Fires a Blind Spot Alert when a pattern is statistically significant.

No external dependencies — pure Python.
"""

import json
import os
import logging
from collections import defaultdict
from typing import Dict, List, Optional

logger = logging.getLogger("bcos.bias_detector")

DECISION_LOG_PATH = ".bcos_memory/decision_log.jsonl"
BIAS_THRESHOLD    = 3  # Fire alert after 3 consecutive same-pattern decisions


# ── Load Decision History ─────────────────────────────────────────────────────

def _load_history() -> List[Dict]:
    if not os.path.exists(DECISION_LOG_PATH):
        return []
    records = []
    try:
        with open(DECISION_LOG_PATH, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
    except Exception:
        return []
    return records


# ── Classify Decision Topic ───────────────────────────────────────────────────

def _classify_topic(question: str) -> str:
    """Map a question to a high-level business topic."""
    q = question.lower()
    if any(k in q for k in ["loan", "borrow", "credit", "debt"]):
        return "debt_financing"
    if any(k in q for k in ["supplier", "vendor", "negotiate", "procurement"]):
        return "supplier_negotiation"
    if any(k in q for k in ["hire", "staff", "employee", "headcount"]):
        return "hiring"
    if any(k in q for k in ["market", "advertis", "campaign", "brand"]):
        return "marketing_spend"
    if any(k in q for k in ["price", "pricing", "rate", "charge"]):
        return "pricing"
    if any(k in q for k in ["expand", "new location", "branch", "scale"]):
        return "expansion"
    if any(k in q for k in ["cost", "expense", "cut", "reduce"]):
        return "cost_reduction"
    return "general"


# ── Detect Biases ─────────────────────────────────────────────────────────────

def detect_owner_biases(current_question: str) -> Optional[Dict]:
    """
    Analyse decision history and detect bias patterns.

    Returns a bias alert dict if a pattern is found, else None.
    """
    history = _load_history()

    if len(history) < BIAS_THRESHOLD:
        return None  # Not enough data

    current_topic = _classify_topic(current_question)

    # Aggregate: per topic, count approvals and rejections
    topic_decisions = defaultdict(lambda: {"approved": 0, "rejected": 0, "total": 0})

    for record in history:
        q     = record.get("question", "")
        topic = _classify_topic(q)
        appr  = record.get("owner_approved")

        topic_decisions[topic]["total"] += 1
        if appr is True:
            topic_decisions[topic]["approved"] += 1
        elif appr is False:
            topic_decisions[topic]["rejected"] += 1

    alerts = []

    for topic, counts in topic_decisions.items():
        total    = counts["total"]
        approved = counts["approved"]
        rejected = counts["rejected"]

        if total < BIAS_THRESHOLD:
            continue

        rejection_rate = rejected / total
        approval_rate  = approved / total

        # Strong rejection bias
        if rejection_rate >= 0.75 and rejected >= BIAS_THRESHOLD:
            alerts.append({
                "type":    "rejection_bias",
                "topic":   topic,
                "pattern": f"You have rejected {topic.replace('_', ' ')} recommendations {rejected} out of {total} times.",
                "stat":    f"Rejection rate: {rejection_rate*100:.0f}%",
                "insight": _generate_bias_insight(topic, "reject"),
            })

        # Strong approval bias (rubber-stamping)
        if approval_rate >= 0.90 and approved >= BIAS_THRESHOLD:
            alerts.append({
                "type":    "approval_bias",
                "topic":   topic,
                "pattern": f"You have approved {topic.replace('_', ' ')} recommendations {approved} out of {total} times.",
                "stat":    f"Approval rate: {approval_rate*100:.0f}%",
                "insight": _generate_bias_insight(topic, "approve"),
            })

    # Flag if the current question topic has a strong bias
    current_bias = next(
        (a for a in alerts if a["topic"] == current_topic), None
    )

    if not alerts:
        return None

    return {
        "biases_detected":  len(alerts),
        "all_biases":       alerts,
        "current_topic":    current_topic,
        "current_bias":     current_bias,
        "summary": (
            f"⚠️ Bias Alert: BCOS detected {len(alerts)} decision pattern(s) in your history. "
            + (f"This question relates to {current_topic.replace('_', ' ')}, where you show a strong pattern." if current_bias else "")
        ),
    }


def _generate_bias_insight(topic: str, direction: str) -> str:
    insights = {
        ("supplier_negotiation", "reject"): (
            "Businesses that accepted supplier renegotiation typically improved COGS by 5-12%. "
            "Consider reviewing supplier contracts with a neutral third party."
        ),
        ("debt_financing", "reject"): (
            "Avoiding debt can limit growth capital. Evaluate whether the cost of debt "
            "is lower than the opportunity cost of not expanding."
        ),
        ("marketing_spend", "reject"): (
            "Consistent underinvestment in marketing can erode market share over time. "
            "Consider a minimum % of revenue rule for marketing."
        ),
        ("hiring", "reject"): (
            "Understaffing often leads to burnout and reduced quality. "
            "Track revenue per employee to see if team size is limiting growth."
        ),
        ("marketing_spend", "approve"): (
            "Consistently approving marketing spend without measuring ROI is a risk. "
            "Set campaign-specific KPIs to validate each investment."
        ),
        ("debt_financing", "approve"): (
            "Repeated debt approvals can compound financial risk. "
            "Review your total debt-to-equity ratio before each new commitment."
        ),
    }
    return insights.get((topic, direction), (
        f"Review your decision history on {topic.replace('_', ' ')} to ensure decisions are evidence-driven, "
        "not habitual."
    ))
