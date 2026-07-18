"""
BCOS Memory Manager
===================
Combines Decision Memory, Session Memory, and Long Term Memory for the MVP.
Logs memory locally in `.bcos_memory` directory as JSON files.
"""

import json
import os
import datetime
import logging

logger = logging.getLogger("bcos.memory")
MEMORY_DIR = ".bcos_memory"

class MemoryManager:
    def __init__(self):
        os.makedirs(MEMORY_DIR, exist_ok=True)
        self.decision_log_path = os.path.join(MEMORY_DIR, "decision_log.jsonl")
        self.session_data_path = os.path.join(MEMORY_DIR, "session_data.json")
        self.monitor_log_path  = os.path.join(MEMORY_DIR, "monitor_log.jsonl")

    # ── Decision Memory ───────────────────────────────────────────────────────────

    def log_decision(self, workspace: dict, owner_approved: bool = None):
        """Logs a completed cognitive cycle and its final decision."""
        record = {
            "cycle_id":          workspace.get("cycle_id"),
            "timestamp":         datetime.datetime.utcnow().isoformat(),
            "question":          workspace.get("owner_question"),
            "final_decision":    workspace.get("final_decision"),
            "confidence":        workspace.get("confidence"),
            "governance_passed": workspace.get("governance_passed"),
            "owner_approved":    owner_approved,
            "loop_count":        workspace.get("loop_count"),
        }
        with open(self.decision_log_path, "a") as f:
            f.write(json.dumps(record) + "\n")
        logger.info("[Memory] Decision logged for cycle %s", record["cycle_id"])

    # ── Session & Long Term Memory ────────────────────────────────────────────────

    def save_session(self, profile: dict):
        """Save business profile and DNA to persist across sessions."""
        with open(self.session_data_path, "w") as f:
            json.dump(profile, f, indent=2)
        logger.info("[Memory] Session profile saved.")

    def load_session(self) -> dict:
        """Load business profile. Returns empty dict if not found."""
        if os.path.exists(self.session_data_path):
            with open(self.session_data_path, "r") as f:
                return json.load(f)
        return {}

    # ── Monitor Logging ───────────────────────────────────────────────────────────

    def log_monitor_event(self, event_type: str, payload: dict):
        """Log events from the Task Monitor Agent."""
        record = {
            "timestamp":  datetime.datetime.utcnow().isoformat(),
            "event_type": event_type,
            "payload":    payload,
        }
        with open(self.monitor_log_path, "a") as f:
            f.write(json.dumps(record) + "\n")

# Global singleton
_memory = MemoryManager()

def get_memory_manager() -> MemoryManager:
    return _memory
