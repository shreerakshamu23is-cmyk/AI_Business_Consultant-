"""
BCOS Gemma Client
=================
Handles all communication with the Gemma model via Ollama.
Change OLLAMA_HOST to point at the machine running Ollama.
"""

import json
import logging
import requests
from typing import Optional

logger = logging.getLogger("bcos.gemma")

# ── Config ────────────────────────────────────────────────────────────────────
OLLAMA_HOST  = "http://localhost:11434"   # Change this if Ollama is on another IP
MODEL_NAME   = "gemma3:4b"               # or "gemma3:1b" for faster/lighter
TIMEOUT      = 120                        # seconds

# ── Core call ─────────────────────────────────────────────────────────────────

def ask_gemma(prompt: str, system: str = "", temperature: float = 0.7) -> str:
    """
    Send a prompt to Gemma via Ollama and return the raw text response.

    Args:
        prompt:      The user/task prompt.
        system:      Optional system instruction (sets Gemma's persona/role).
        temperature: 0.0 = deterministic, 1.0 = creative. Default 0.7.

    Returns:
        Raw string response from Gemma.
        Returns an error string on failure (never raises, so the loop keeps running).
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model":    MODEL_NAME,
        "messages": messages,
        "stream":   False,
        "options":  {"temperature": temperature},
    }

    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/chat",
            json=payload,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"].strip()

    except requests.exceptions.ConnectionError:
        logger.error("[Gemma] Cannot connect to Ollama at %s", OLLAMA_HOST)
        return '{"error": "Ollama not reachable. Is it running on the target machine?"}'

    except requests.exceptions.Timeout:
        logger.error("[Gemma] Request timed out after %ds", TIMEOUT)
        return '{"error": "Gemma timed out. Try a smaller model or increase TIMEOUT."}'

    except Exception as e:
        logger.error("[Gemma] Unexpected error: %s", e)
        return f'{{"error": "{str(e)}"}}'


def ask_gemma_json(prompt: str, system: str = "", retries: int = 3) -> dict:
    """
    Like ask_gemma() but parses the response as JSON.
    Retries up to `retries` times if parsing fails.
    Always returns a dict — never raises.
    """
    for attempt in range(1, retries + 1):
        raw = ask_gemma(prompt, system=system)
        try:
            # Strip markdown code fences if Gemma wraps output in ```json ... ```
            clean = raw.strip()
            if clean.startswith("```"):
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            return json.loads(clean.strip())
        except json.JSONDecodeError:
            logger.warning("[Gemma] JSON parse failed (attempt %d/%d)", attempt, retries)
            if attempt == retries:
                logger.error("[Gemma] All retries exhausted. Returning raw fallback.")
                return {"raw": raw, "parse_error": True}
    return {}


def check_ollama_health() -> bool:
    """Returns True if Ollama is reachable and the model is available."""
    try:
        resp = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        models = [m["name"] for m in resp.json().get("models", [])]
        if not any(m.startswith(MODEL_NAME.split(":")[0]) for m in models):
            logger.warning(
                "[Gemma] Model '%s' not found. Available: %s", MODEL_NAME, models
            )
            return False
        return True
    except Exception:
        return False
