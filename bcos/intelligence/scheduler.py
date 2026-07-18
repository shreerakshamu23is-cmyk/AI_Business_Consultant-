"""
BCOS — Autonomous Loop Scheduler
==================================
Runs the BCOS advisory cycle automatically on a background loop
without requiring manual user triggers.

Features:
- Runs every 24 hours (or simulated days for demo/hackathon).
- Generates a "Morning Briefing" on each iteration.
- Integrates with Python's schedule/threading system.
"""

import time
import threading
import logging
from typing import Callable, Optional
from bcos.agent import execute_advisory_cycle

logger = logging.getLogger("bcos.scheduler")

# Background thread handle
_loop_thread: Optional[threading.Thread] = None
_loop_active: bool = False


def start_autonomous_loop(
    on_cycle_complete: Callable[[dict], None],
    interval_seconds: int = 60,  # Default to 60s for demo, can be 86400 for 24h
    params_provider: Optional[Callable[[], dict]] = None
):
    """
    Start the autonomous loop in a background thread.
    
    params_provider is a function returning the latest inputs:
    {
        "question": str, "revenue": float, "expenses": float,
        "cash": float, "target_margin": float, "business_name": str,
        "industry": str, "owner_constraints": list
    }
    """
    global _loop_thread, _loop_active
    if _loop_active:
        logger.info("[Scheduler] Autonomous loop is already running.")
        return

    _loop_active = True
    
    def loop_runner():
        logger.info("[Scheduler] Autonomous background thread started.")
        while _loop_active:
            try:
                # Resolve parameters dynamically
                params = params_provider() if params_provider else {
                    "question": "Assess current business health and run optimization.",
                    "revenue": 500000.0,
                    "expenses": 420000.0,
                    "cash": 600000.0,
                    "target_margin": 20.0,
                    "business_name": "My Retail Store",
                    "industry": "Retail",
                    "owner_constraints": []
                }
                
                logger.info("[Scheduler] Launching autonomous cycle...")
                workspace = execute_advisory_cycle(
                    question=params.get("question"),
                    revenue=params.get("revenue"),
                    expenses=params.get("expenses"),
                    cash=params.get("cash"),
                    target_margin=params.get("target_margin"),
                    business_name=params.get("business_name"),
                    industry=params.get("industry"),
                    owner_constraints=params.get("owner_constraints")
                )
                
                # Callback to notify UI / listener
                on_cycle_complete(workspace)
                
            except Exception as e:
                logger.error("[Scheduler] Error in autonomous cycle: %s", e)
            
            # Wait for next interval
            for _ in range(interval_seconds):
                if not _loop_active:
                    break
                time.sleep(1)
                
        logger.info("[Scheduler] Autonomous background thread stopped.")

    _loop_thread = threading.Thread(target=loop_runner, daemon=True)
    _loop_thread.start()


def stop_autonomous_loop():
    """Stop the background autonomous loop."""
    global _loop_active
    _loop_active = False
    logger.info("[Scheduler] Loop stop requested.")
