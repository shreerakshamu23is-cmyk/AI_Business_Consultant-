"""
BCOS Database Client — Supabase + Local Fallback
=================================================
All persistent data flows through here.
- If SUPABASE_URL is set in .env → uses Supabase Postgres
- Otherwise → falls back to local .bcos_memory/ JSON files

Supabase Schema (run these SQL statements in your Supabase SQL editor):

    CREATE TABLE decision_logs (
        id            BIGSERIAL PRIMARY KEY,
        cycle_id      TEXT,
        created_at    TIMESTAMPTZ DEFAULT NOW(),
        question      TEXT,
        final_decision TEXT,
        confidence    INT,
        governance_passed BOOLEAN,
        owner_approved    BOOLEAN,
        loop_count    INT,
        business_name TEXT,
        industry      TEXT
    );

    CREATE TABLE business_profiles (
        id            BIGSERIAL PRIMARY KEY,
        business_name TEXT UNIQUE,
        industry      TEXT,
        revenue       FLOAT,
        expenses      FLOAT,
        cash          FLOAT,
        target_margin FLOAT,
        risk_tolerance TEXT,
        onboarded_at  TIMESTAMPTZ DEFAULT NOW(),
        last_seen_at  TIMESTAMPTZ DEFAULT NOW()
    );

    CREATE TABLE margin_history (
        id            BIGSERIAL PRIMARY KEY,
        business_name TEXT,
        recorded_at   TIMESTAMPTZ DEFAULT NOW(),
        margin        FLOAT
    );

    CREATE TABLE owner_feedback (
        id            BIGSERIAL PRIMARY KEY,
        cycle_id      TEXT,
        feedback_type TEXT,  -- 'worked', 'partial', 'failed'
        logged_at     TIMESTAMPTZ DEFAULT NOW()
    );
"""

import os
import json
import datetime
import logging

logger = logging.getLogger("bcos.db")

# ── Try to load Supabase credentials ─────────────────────────────────────────

_supabase_client = None

def _get_client():
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client
    try:
        from dotenv import load_dotenv
        load_dotenv()
        url  = os.environ.get("SUPABASE_URL", "")
        key  = os.environ.get("SUPABASE_ANON_KEY", "")
        if url and key and not url.startswith("https://your-"):
            from supabase import create_client
            _supabase_client = create_client(url, key)
            logger.info("[DB] Supabase client initialized")
            return _supabase_client
    except Exception as e:
        logger.warning("[DB] Supabase not available (%s) — using local files", e)
    return None


# ── Local File Fallback Paths ─────────────────────────────────────────────────

_MEMORY_DIR      = ".bcos_memory"
_DECISIONS_FILE  = os.path.join(_MEMORY_DIR, "decision_log.jsonl")
_PROFILE_FILE    = os.path.join(_MEMORY_DIR, "business_profile.json")
_MARGIN_FILE     = os.path.join(_MEMORY_DIR, "margin_history.jsonl")
_FEEDBACK_FILE   = os.path.join(_MEMORY_DIR, "feedback_log.jsonl")

def _ensure_dir():
    os.makedirs(_MEMORY_DIR, exist_ok=True)


# ── Decision Logging ──────────────────────────────────────────────────────────

def log_decision(workspace: dict, owner_approved: bool = None) -> bool:
    """Log a completed cognitive cycle result."""
    record = {
        "cycle_id":          workspace.get("cycle_id"),
        "created_at":        datetime.datetime.utcnow().isoformat(),
        "question":          workspace.get("owner_question"),
        "final_decision":    workspace.get("final_decision"),
        "confidence":        workspace.get("confidence"),
        "governance_passed": workspace.get("governance_passed"),
        "owner_approved":    owner_approved,
        "loop_count":        workspace.get("loop_count"),
        "business_name":     workspace.get("business_name"),
        "industry":          workspace.get("industry"),
    }
    client = _get_client()
    if client:
        try:
            client.table("decision_logs").insert(record).execute()
            logger.info("[DB] Decision logged to Supabase (cycle=%s)", record["cycle_id"])
            return True
        except Exception as e:
            logger.warning("[DB] Supabase insert failed: %s — falling back to local", e)

    _ensure_dir()
    with open(_DECISIONS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    logger.info("[DB] Decision logged locally (cycle=%s)", record["cycle_id"])
    return True


# ── Business Profile ──────────────────────────────────────────────────────────

def save_profile(profile: dict) -> bool:
    """Save or update business profile. `profile` must include `business_name`."""
    profile["last_seen_at"] = datetime.datetime.utcnow().isoformat()
    if "onboarded_at" not in profile:
        profile["onboarded_at"] = datetime.datetime.utcnow().isoformat()

    client = _get_client()
    if client:
        try:
            client.table("business_profiles")\
                  .upsert(profile, on_conflict="business_name").execute()
            logger.info("[DB] Profile saved to Supabase")
            return True
        except Exception as e:
            logger.warning("[DB] Supabase upsert failed: %s", e)

    _ensure_dir()
    with open(_PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)
    return True


def load_profile(business_name: str = None) -> dict:
    """Load business profile. Returns {} if not found."""
    client = _get_client()
    if client and business_name:
        try:
            res = client.table("business_profiles")\
                        .select("*")\
                        .eq("business_name", business_name)\
                        .limit(1).execute()
            if res.data:
                return res.data[0]
        except Exception as e:
            logger.warning("[DB] Supabase load failed: %s", e)

    if os.path.exists(_PROFILE_FILE):
        try:
            with open(_PROFILE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


# ── Margin History ────────────────────────────────────────────────────────────

def append_margin(business_name: str, margin: float) -> None:
    """Record this cycle's margin for crisis trajectory detection."""
    record = {
        "business_name": business_name,
        "recorded_at":   datetime.datetime.utcnow().isoformat(),
        "margin":        margin,
    }
    client = _get_client()
    if client:
        try:
            client.table("margin_history").insert(record).execute()
            return
        except Exception as e:
            logger.warning("[DB] Margin history Supabase failed: %s", e)

    _ensure_dir()
    with open(_MARGIN_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def get_margin_history(business_name: str, limit: int = 10) -> list:
    """Retrieve recent margin history for a business."""
    client = _get_client()
    if client:
        try:
            res = client.table("margin_history")\
                        .select("margin")\
                        .eq("business_name", business_name)\
                        .order("recorded_at", desc=True)\
                        .limit(limit).execute()
            if res.data:
                return [r["margin"] for r in reversed(res.data)]
        except Exception as e:
            logger.warning("[DB] Margin history load failed: %s", e)

    if os.path.exists(_MARGIN_FILE):
        try:
            margins = []
            with open(_MARGIN_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    rec = json.loads(line.strip())
                    if rec.get("business_name") == business_name:
                        margins.append(rec["margin"])
            return margins[-limit:] if len(margins) > limit else margins
        except Exception:
            pass
    return []


# ── Outcome Feedback ──────────────────────────────────────────────────────────

def log_feedback(cycle_id: str, feedback_type: str) -> None:
    """Log owner's outcome feedback ('worked', 'partial', 'failed')."""
    record = {
        "cycle_id":      cycle_id,
        "feedback_type": feedback_type,
        "logged_at":     datetime.datetime.utcnow().isoformat(),
    }
    client = _get_client()
    if client:
        try:
            client.table("owner_feedback").insert(record).execute()
            return
        except Exception as e:
            logger.warning("[DB] Feedback Supabase failed: %s", e)

    _ensure_dir()
    with open(_FEEDBACK_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


# ── Day Stats ─────────────────────────────────────────────────────────────────

def get_day_stats(business_name: str) -> dict:
    """Returns day number and streak from first interaction."""
    profile = load_profile(business_name)
    onboarded_at = profile.get("onboarded_at")
    if not onboarded_at:
        return {"day_number": 1, "streak": 1}
    try:
        start = datetime.datetime.fromisoformat(onboarded_at.replace("Z", ""))
        now   = datetime.datetime.utcnow()
        day_number = max(1, (now - start).days + 1)
        return {"day_number": day_number, "streak": day_number}
    except Exception:
        return {"day_number": 1, "streak": 1}
