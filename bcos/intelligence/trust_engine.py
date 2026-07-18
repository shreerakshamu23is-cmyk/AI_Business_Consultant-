"""
BCOS — Dynamic Trust Engine
==============================
Evidence source reliability evolves after every cycle.
Sources that produced governance failures or low confidence get downweighted.
Sources that enabled high-confidence, approved decisions get upweighted.

Trust scores are persisted in .bcos_memory/trust_scores.json.
No external dependencies.
"""

import json
import os
import logging
from typing import Dict

logger = logging.getLogger("bcos.trust_engine")

TRUST_FILE = ".bcos_memory/trust_scores.json"

DEFAULT_TRUST_SCORES = {
    "kpis":          1.00,
    "benchmark":     0.88,
    "scorecard":     0.85,
    "alerts":        1.00,
    "simulation":    0.90,
    "opportunities": 0.70,
    "monte_carlo":   0.92,
    "knowledge_graph": 0.80,
    "vector_memory": 0.78,
}

LEARNING_RATE = 0.05  # How fast trust scores adjust


def load_trust_scores() -> Dict[str, float]:
    """Load persisted trust scores, or return defaults."""
    if not os.path.exists(TRUST_FILE):
        return dict(DEFAULT_TRUST_SCORES)
    try:
        with open(TRUST_FILE, "r") as f:
            loaded = json.load(f)
        # Merge with defaults to handle new sources
        scores = dict(DEFAULT_TRUST_SCORES)
        scores.update(loaded)
        return scores
    except Exception:
        return dict(DEFAULT_TRUST_SCORES)


def save_trust_scores(scores: Dict[str, float]):
    """Persist trust scores to disk."""
    os.makedirs(".bcos_memory", exist_ok=True)
    try:
        with open(TRUST_FILE, "w") as f:
            json.dump(scores, f, indent=2)
    except Exception as e:
        logger.warning("[TrustEngine] Could not save trust scores: %s", e)


def update_trust_scores(workspace: dict, owner_approved: bool = None) -> Dict[str, float]:
    """
    Update trust scores after a cycle completes.

    - High confidence + governance pass + owner approved → reward contributing sources
    - Low confidence + governance fail + owner rejected → penalise contributing sources
    """
    scores = load_trust_scores()

    confidence = workspace.get("confidence", 65)
    gov_passed = workspace.get("governance_passed", True)

    # Determine update direction
    if confidence >= 80 and gov_passed and owner_approved is True:
        direction = +1   # reward
        magnitude = LEARNING_RATE
    elif confidence < 60 or not gov_passed or owner_approved is False:
        direction = -1   # penalise
        magnitude = LEARNING_RATE
    else:
        return scores    # Neutral — no update

    # Update all active evidence sources
    active_sources = list(workspace.get("fused_evidence", {}).get("trust_scores", {}).keys())
    if not active_sources:
        active_sources = list(DEFAULT_TRUST_SCORES.keys())

    for source in active_sources:
        if source in scores:
            delta = direction * magnitude
            scores[source] = round(max(0.30, min(1.00, scores[source] + delta)), 4)

    save_trust_scores(scores)
    logger.info("[TrustEngine] Trust scores updated. Direction: %s", "reward" if direction == 1 else "penalise")
    return scores


def get_weighted_evidence(evidence: dict, trust_scores: Dict[str, float]) -> Dict:
    """
    Apply trust scores as weights to evidence sources.
    Returns a trust-weighted summary.
    """
    weighted = {}
    for source, data in evidence.items():
        trust = trust_scores.get(source, 0.70)
        weighted[source] = {
            "data":  data,
            "trust": trust,
        }
    return weighted


def get_trust_summary(scores: Dict[str, float]) -> str:
    """Human-readable summary of trust scores."""
    top    = max(scores, key=scores.get)
    bottom = min(scores, key=scores.get)
    return (
        f"Most trusted source: {top} ({scores[top]*100:.0f}%). "
        f"Least trusted: {bottom} ({scores[bottom]*100:.0f}%). "
        f"Trust scores evolve every cycle based on outcomes."
    )
