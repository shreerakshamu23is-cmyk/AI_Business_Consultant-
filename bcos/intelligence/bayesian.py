"""
BCOS — Bayesian Confidence Engine
===================================
Replaces subjective confidence scoring with mathematically grounded
Bayesian updates.

Prior: historical average confidence from Decision Memory
Likelihood: evidence from KPIs, stress tests, governance
Posterior: updated confidence = weighted combination

No external dependencies — pure Python math.
"""

import math
import os
import json
import statistics
from typing import Dict, List


# ── Bayesian Update ───────────────────────────────────────────────────────────

def bayesian_confidence_update(
    prior: float,
    evidence_signals: List[Dict],
) -> Dict:
    """
    Compute a posterior confidence from a prior and a list of evidence signals.

    Each signal is:
        {
            "name": "stress_test_pass",
            "strength": 0.85,       # How strong this evidence is (0-1)
            "direction": "positive" # "positive" or "negative"
        }

    Returns posterior confidence (0-100) and a breakdown of the update.
    """
    # Convert prior from 0-100 to 0-1 probability
    p = max(0.01, min(0.99, prior / 100.0))

    log_odds = math.log(p / (1 - p))  # Convert to log-odds space

    # Apply each evidence signal as a Bayesian update
    updates = []
    for sig in evidence_signals:
        strength  = max(0.01, min(0.99, sig.get("strength", 0.5)))
        direction = sig.get("direction", "positive")

        # Evidence strength as log-odds delta
        if direction == "positive":
            delta = math.log(strength / (1 - strength))
        else:
            delta = math.log((1 - strength) / strength)

        log_odds += delta
        updates.append({
            "signal":    sig.get("name", "unknown"),
            "direction": direction,
            "delta":     round(delta, 4),
        })

    # Convert back from log-odds to probability
    posterior_p = 1 / (1 + math.exp(-log_odds))
    posterior   = round(posterior_p * 100, 1)
    posterior   = max(10.0, min(99.0, posterior))  # Clamp to [10, 99]

    return {
        "prior_confidence":     prior,
        "posterior_confidence": posterior,
        "delta":                round(posterior - prior, 1),
        "evidence_applied":     updates,
        "interpretation":       _interpret(posterior),
    }


def _interpret(confidence: float) -> str:
    if confidence >= 85:
        return "High confidence — ready to commit."
    elif confidence >= 70:
        return "Moderate confidence — proceed with monitoring."
    elif confidence >= 55:
        return "Low confidence — gather more data or pilot first."
    else:
        return "Very low confidence — major uncertainty remains."


# ── Prior Estimation from Decision Memory ─────────────────────────────────────

def estimate_prior_from_memory(decision_log_path: str = ".bcos_memory/decision_log.jsonl") -> float:
    """
    Read past decision cycles from memory and compute a historical average
    confidence as the Bayesian prior.

    Falls back to 50.0 (maximum uncertainty) if no history exists.
    """
    if not os.path.exists(decision_log_path):
        return 50.0

    past_confidences = []
    try:
        with open(decision_log_path, "r") as f:
            for line in f:
                record = json.loads(line.strip())
                c = record.get("confidence")
                if c is not None:
                    past_confidences.append(float(c))
    except Exception:
        return 50.0

    if not past_confidences:
        return 50.0

    # Use the last 10 cycles for a recency-weighted prior
    recent = past_confidences[-10:]
    return round(statistics.mean(recent), 1)


# ── Build Evidence Signals from Workspace ─────────────────────────────────────

def build_evidence_signals(workspace: dict) -> List[Dict]:
    """
    Convert workspace state into a list of evidence signals for Bayesian update.
    """
    signals = []

    # KPI-based signals
    kpis = workspace.get("evidence", {}).get("kpis", {})
    margin = kpis.get("margin", 0)
    health = kpis.get("health_score", 50)
    risk   = kpis.get("risk_level", "High")

    if margin >= 20:
        signals.append({"name": "margin_healthy", "strength": 0.80, "direction": "positive"})
    elif margin < 5:
        signals.append({"name": "margin_critical", "strength": 0.80, "direction": "negative"})

    if health >= 70:
        signals.append({"name": "health_score_good", "strength": 0.75, "direction": "positive"})
    elif health < 40:
        signals.append({"name": "health_score_poor", "strength": 0.75, "direction": "negative"})

    if risk == "Low":
        signals.append({"name": "risk_low", "strength": 0.70, "direction": "positive"})
    elif risk in ("High", "Critical"):
        signals.append({"name": "risk_high", "strength": 0.70, "direction": "negative"})

    # Governance signals
    if workspace.get("governance_passed"):
        signals.append({"name": "governance_pass", "strength": 0.85, "direction": "positive"})
    else:
        signals.append({"name": "governance_fail", "strength": 0.90, "direction": "negative"})

    # Stress test signals
    stress_tests = workspace.get("stress_tests", [])
    passes = sum(1 for t in stress_tests if t.get("result") == "PASS")
    total  = len(stress_tests) if stress_tests else 1
    pass_rate = passes / total
    if pass_rate >= 0.8:
        signals.append({"name": "stress_tests_pass", "strength": 0.78, "direction": "positive"})
    elif pass_rate < 0.5:
        signals.append({"name": "stress_tests_fail", "strength": 0.78, "direction": "negative"})

    # Committee consensus signals
    opinions = workspace.get("committee_opinions", {})
    approvals = sum(
        1 for p, o in opinions.items()
        if isinstance(o, dict) and o.get("position") == "Approve"
        and p != "Devil's Advocate"
    )
    if approvals == 3:
        signals.append({"name": "committee_unanimous_approve", "strength": 0.82, "direction": "positive"})
    elif approvals == 0:
        signals.append({"name": "committee_unanimous_reject", "strength": 0.82, "direction": "negative"})

    # Cash runway
    runway = workspace.get("cash_runway_months", 999)
    if runway < 3:
        signals.append({"name": "cash_runway_critical", "strength": 0.88, "direction": "negative"})
    elif runway > 12:
        signals.append({"name": "cash_runway_healthy", "strength": 0.72, "direction": "positive"})

    return signals
