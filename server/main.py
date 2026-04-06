from __future__ import annotations

"""
InnerLight ingress server.

This is the real first-touch boundary for all user input.
Every turn passes through runtime_entrypoint_wired.handle_user_turn()
before any model interaction occurs.

Endpoints:
  GET  /                   — minimal chat UI (served inline)
  POST /chat               — route a user turn through InnerLight ingress
  GET  /healthz            — confirm host liveness
  GET  /agents             — list revealed agents
  PATCH /agents/{agent_id} — update agent tone / language / emphasis
  DELETE /agents/{agent_id}— delete an agent
  GET  /sessions           — list resolved sessions (signal + resolution pairs)

Run:
  cd innerlight_v_next
  pip install fastapi uvicorn[standard]
  python -m server.main
  # or:
  uvicorn server.main:app --reload --port 8010
"""

import json
import logging
import os
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles

# Wire the runtime package root so imports resolve correctly.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from runtime.entry.runtime_entrypoint_wired import (
    handle_user_turn,
    router as _runtime_router,
)
from runtime.signal.signal_engine import SignalEngine

# Host identity — configurable per deployment via INNERLIGHT_HOST env var.
# Set this to match the provider this ingress server is routing toward.
# Examples: claude, gpt, grok
# Defaults to "claude" for this UI ingress deployment.
MODEL_HOST: str = (
    os.environ.get("INNERLIGHT_HOST", "claude").strip().lower() or "claude"
)

# Dynamic provider routing by response type (WQ-dynamic-routing).
# INNERLIGHT_RESOLUTION_MODEL   — provider for resolution turns (response_type == "resolve")
# INNERLIGHT_CLARIFICATION_MODEL — provider for all other general_conversation turns
# Both fall back to MODEL_HOST (INNERLIGHT_HOST) when not set.
_RESOLUTION_MODEL: str = (
    os.environ.get("INNERLIGHT_RESOLUTION_MODEL", "").strip().lower() or ""
)
_CLARIFICATION_MODEL: str = (
    os.environ.get("INNERLIGHT_CLARIFICATION_MODEL", "").strip().lower() or ""
)

# ── Model handler wiring ────────────────────────────────────────────────────
# INNERLIGHT_HOST selects which provider is bound at startup.
# Values: "claude" (default) | "gpt"
# Each provider requires its own API key env var.
# No per-turn switching — host is fixed for the lifetime of the process.
#
# To add a provider: implement a handler function and add a branch below.
# Do not add host-specific reasoning forks; InnerLight runtime stays the
# reasoning authority regardless of which generation backend is selected.

_ANTHROPIC_API_KEY: str = os.environ.get("ANTHROPIC_API_KEY", "").strip()
_OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY", "").strip()
_CLAUDE_MODEL: str = os.environ.get(
    "INNERLIGHT_CLAUDE_MODEL", "claude-sonnet-4-6"
).strip()
_GPT_MODEL: str = os.environ.get("INNERLIGHT_GPT_MODEL", "gpt-4o").strip()

_log_setup = False
_wiring_errors: dict[str, str] = {}
_active_host: str = "none"
_host_registry: dict = {}

# WQ-057: Build per-provider registry — wire every available provider so
# _dispatch() can select per resolved_provider at turn time.
# Startup default (MODEL_HOST) is also wired as conversation_handler for
# backward-compat with callers that read conversation_handler directly.

if _ANTHROPIC_API_KEY:
    try:
        import anthropic as _anthropic

        _anthropic_client = _anthropic.Anthropic(api_key=_ANTHROPIC_API_KEY)

        def _claude_conversation_handler(payload: dict[str, str]) -> str:
            """Send structured payload to Claude using separate channels.

            payload keys:
                system_context — InnerLight runtime instruction material.
                                 Sent via the Anthropic ``system`` parameter
                                 so Claude treats it as authoritative config.
                user_input     — The human's words only.  Sent as the sole
                                 user message.
                _user_id       — Resolved from thread-local set by /chat endpoint.
                                 Not present in payload; not forwarded to model.
            """
            system_ctx = payload.get("system_context") or ""
            user_input = payload.get("user_input") or ""
            user_id: str = getattr(_tls, "current_user_id", None) or "default"

            # Append the incoming user turn to history before the API call.
            _append_to_history(user_id, "user", user_input)

            # Build the messages list from bounded per-user history.
            messages = list(_user_history(user_id))

            kwargs: dict = {
                "model": _CLAUDE_MODEL,
                "max_tokens": 1024,
                "messages": messages,
            }
            if system_ctx:
                kwargs["system"] = system_ctx
            message = _anthropic_client.messages.create(**kwargs)
            response = message.content[0].text

            # Append assistant response to history.
            _append_to_history(user_id, "assistant", response)
            return response

        _host_registry["claude"] = _claude_conversation_handler
    except Exception as _e:
        _wiring_errors["claude"] = repr(_e)
else:
    _wiring_errors["claude"] = "ANTHROPIC_API_KEY not set"

if _OPENAI_API_KEY:
    try:
        import openai as _openai

        _openai_client = _openai.OpenAI(api_key=_OPENAI_API_KEY)

        def _gpt_conversation_handler(payload: dict[str, str]) -> str:
            """Send structured payload to GPT using separate channels.

            payload keys:
                system_context — InnerLight runtime instruction material.
                                 Sent as a ``system`` role message so GPT
                                 treats it as authoritative instruction.
                user_input     — The human's words only.  Sent as user message.
                _user_id       — Resolved from thread-local set by /chat endpoint.
                                 Not present in payload; not forwarded to model.
            """
            system_ctx = payload.get("system_context") or ""
            user_input = payload.get("user_input") or ""
            user_id: str = getattr(_tls, "current_user_id", None) or "default"

            # Append the incoming user turn to history before the API call.
            _append_to_history(user_id, "user", user_input)

            # Build messages: optional system message, then bounded history.
            messages: list[dict[str, str]] = []
            if system_ctx:
                messages.append({"role": "system", "content": system_ctx})
            messages.extend(_user_history(user_id))

            completion = _openai_client.chat.completions.create(
                model=_GPT_MODEL,
                max_tokens=1024,
                messages=messages,
            )
            response = completion.choices[0].message.content or ""

            # Append assistant response to history.
            _append_to_history(user_id, "assistant", response)
            return response

        _host_registry["gpt"] = _gpt_conversation_handler
    except Exception as _e:
        _wiring_errors["gpt"] = repr(_e)
else:
    _wiring_errors["gpt"] = "OPENAI_API_KEY not set"

# Assign registry to router (WQ-057).
_runtime_router.host_registry = _host_registry

# Bind startup-selected host as conversation_handler for backward-compat.
if MODEL_HOST in _host_registry:
    _runtime_router.conversation_handler = _host_registry[MODEL_HOST]
    _active_host = MODEL_HOST
    _log_setup = True
elif _host_registry:
    # Fallback: use first available provider if MODEL_HOST failed.
    _fallback_host = next(iter(_host_registry))
    _runtime_router.conversation_handler = _host_registry[_fallback_host]
    _active_host = _fallback_host
    _log_setup = True

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
log = logging.getLogger("innerlight.ingress")

# Log model wiring status now that logger is available.
if _log_setup:
    _model = _GPT_MODEL if _active_host == "gpt" else _CLAUDE_MODEL
    log.info(
        "conversation_handler=%s model=%s registry_providers=%s",
        _active_host,
        _model,
        list(_host_registry.keys()),
    )
else:
    log.warning(
        "conversation_handler_wiring_failed host=%s — falling back to no_handler mode — errors: %s",
        MODEL_HOST,
        _wiring_errors,
    )

app = FastAPI(title="InnerLight Ingress", version="1.0.0")

DIST_DIR = REPO_ROOT / "ui" / "dist"
if DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Agent System — in-memory store (spec: max 7, progressive reveal, no preload)
# ---------------------------------------------------------------------------

_signal_engine = SignalEngine()

_MAX_AGENTS = 7

# Human-readable agent names mapped from signal category.
# Archetype labels are never exposed to the user.
_SIGNAL_TO_AGENT_NAME: dict[str, str] = {
    "decision": "Decision Agent",
    "boundary": "Boundary Agent",
    "creation": "Creation Agent",
    "care": "Care Agent",
    "insight": "Insight Agent",
}

_SIGNAL_TO_AGENT_DESC: dict[str, str] = {
    "decision": "Helps you move forward with clarity when facing choices.",
    "boundary": "Supports you in protecting your energy and setting clear limits.",
    "creation": "Brings your ideas and visions into form.",
    "care": "Holds space for connection, healing, and what matters most.",
    "insight": "Surfaces patterns and deeper meaning beneath the surface.",
}

# Per-tenant agent stores — user_id → {agent_id → agent dict}.
# Agents accumulate progressively per user; none are preloaded.
_TENANT_AGENTS: dict[str, dict[str, dict]] = {}

# Per-tenant session stores — user_id → [session entry, ...].
# Each entry contains: session_id, signal, resolution, timestamp, tag.
# Only resolution-type turns are recorded. No transcript is stored.
_TENANT_SESSIONS: dict[str, list] = {}

# Per-tenant prior signal — user_id → last resolved signal.
# Tracks signal context per user for persistence scoring on next turn.
_TENANT_PRIOR_SIGNAL: dict[str, Optional[str]] = {}

# Per-tenant conversation history — user_id → ordered list of message dicts.
# Each entry: {"role": "user"|"assistant", "content": str}
# Used by UI-path conversation handlers only. In-memory; not persisted.
# Bounded by INNERLIGHT_HISTORY_LIMIT (default 20 turns = 40 messages).
_TENANT_CONVERSATION_HISTORY: dict[str, list[dict[str, str]]] = {}
_HISTORY_TURN_LIMIT: int = int(os.environ.get("INNERLIGHT_HISTORY_LIMIT", "20"))

# Thread-local store for the current request's user_id.
# Set by the /chat endpoint before invoking handle_user_turn so that
# conversation handlers (which receive only the payload dict) can resolve
# the correct per-tenant history without runtime changes.
_tls = threading.local()


def _user_history(user_id: str) -> list[dict[str, str]]:
    """Return the conversation history list for a tenant, creating if absent."""
    if user_id not in _TENANT_CONVERSATION_HISTORY:
        _TENANT_CONVERSATION_HISTORY[user_id] = []
    return _TENANT_CONVERSATION_HISTORY[user_id]


def _append_to_history(user_id: str, role: str, content: str) -> None:
    """Append a message to the tenant's history, enforcing the turn cap.

    A 'turn' is one user + one assistant exchange (2 messages).
    When the cap is exceeded, the oldest user+assistant pair is dropped.
    """
    history = _user_history(user_id)
    history.append({"role": role, "content": content})
    max_messages = _HISTORY_TURN_LIMIT * 2
    if len(history) > max_messages:
        # Drop the oldest turn pair (user + assistant).
        del history[:2]


def _safe_user_id(user_id: str) -> str:
    """Sanitize user_id for safe use as a filename component."""
    safe = "".join(c for c in user_id if c.isalnum() or c in "-_")[:64]
    return safe or "default"


def _user_agents(user_id: str) -> dict[str, dict]:
    """Return the agent store for a tenant, creating it if absent."""
    if user_id not in _TENANT_AGENTS:
        _TENANT_AGENTS[user_id] = {}
    return _TENANT_AGENTS[user_id]


def _user_sessions(user_id: str) -> list:
    """Return the sessions list for a tenant, creating it if absent."""
    if user_id not in _TENANT_SESSIONS:
        _TENANT_SESSIONS[user_id] = []
    return _TENANT_SESSIONS[user_id]


# ---------------------------------------------------------------------------
# Persistence layer — agents and sessions only
# Signal candidates, evaluation scores, and internal runtime state are
# never persisted. Menu unlock state is derived from whether agents /
# sessions are non-empty after load.
# ---------------------------------------------------------------------------

_PERSISTENCE_DIR = REPO_ROOT / "runtime_state" / "persistence"

# WQ-053: sentinel strings that must never appear in a response returned
# to the product surface. If any of these are present the response is
# considered contaminated and is replaced with a safe fallback before
# it is returned to the caller or written to session history.
_CONTAMINATION_SENTINELS: tuple[str, ...] = (
    "[INNERLIGHT IDENTITY CONTEXT]",
    "[INNERLIGHT SIGNAL CONTEXT]",
    "[INNERLIGHT MEMORY CONTEXT]",
    "[INNERLIGHT PERSISTENT CONTEXT]",
    "[/INNERLIGHT IDENTITY CONTEXT]",
    "[/INNERLIGHT SIGNAL CONTEXT]",
    "[/INNERLIGHT MEMORY CONTEXT]",
    "[/INNERLIGHT PERSISTENT CONTEXT]",
)
_CONTAMINATION_FALLBACK = "I'm here. What's on your mind?"


def _is_contaminated(text: str) -> bool:
    """Return True if text contains internal context block markers."""
    return any(sentinel in text for sentinel in _CONTAMINATION_SENTINELS)


def _load_state() -> None:
    """Load persisted agents and sessions for all tenants from disk at startup."""
    try:
        _PERSISTENCE_DIR.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        log.warning("persistence_dir_create_failed err=%s", exc)
        return

    for agents_file in _PERSISTENCE_DIR.glob("agents_*.json"):
        user_id = agents_file.stem[len("agents_") :]
        try:
            loaded = json.loads(agents_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                _TENANT_AGENTS[user_id] = loaded
                log.info("persistence_loaded user=%s agents=%d", user_id, len(loaded))
        except Exception as exc:
            log.warning("persistence_load_failed user=%s agents err=%s", user_id, exc)

    for sessions_file in _PERSISTENCE_DIR.glob("sessions_*.json"):
        user_id = sessions_file.stem[len("sessions_") :]
        try:
            loaded = json.loads(sessions_file.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                _TENANT_SESSIONS[user_id] = loaded
                log.info("persistence_loaded user=%s sessions=%d", user_id, len(loaded))
        except Exception as exc:
            log.warning("persistence_load_failed user=%s sessions err=%s", user_id, exc)


def _save_agents(user_id: str) -> None:
    """Persist agent store for a tenant to disk. Silent on failure."""
    try:
        safe_id = _safe_user_id(user_id)
        (_PERSISTENCE_DIR / f"agents_{safe_id}.json").write_text(
            json.dumps(_user_agents(user_id), indent=2), encoding="utf-8"
        )
    except Exception as exc:
        log.warning("persistence_save_failed user=%s agents err=%s", user_id, exc)


def _save_sessions(user_id: str) -> None:
    """Persist sessions list for a tenant to disk. Silent on failure."""
    try:
        safe_id = _safe_user_id(user_id)
        (_PERSISTENCE_DIR / f"sessions_{safe_id}.json").write_text(
            json.dumps(_user_sessions(user_id), indent=2), encoding="utf-8"
        )
    except Exception as exc:
        log.warning("persistence_save_failed user=%s sessions err=%s", user_id, exc)


# Load persisted state at startup before any requests are served.
_load_state()


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _get_or_reveal_agent(signal_category: str, user_id: str) -> Optional[dict]:
    """
    Return the existing agent for this signal category, or reveal a new one.

    Rules:
      - One agent per signal category per tenant (idempotent reveal).
      - Max 7 agents total per tenant; if cap is reached and no agent exists
        for this signal, return None (cap enforced, no forced generation).
      - Agents are generated only from signal; no manual creation.
    """
    agents = _user_agents(user_id)
    for agent in agents.values():
        if agent["signal"] == signal_category:
            return agent

    if len(agents) >= _MAX_AGENTS:
        return None

    agent_id = str(uuid.uuid4())
    agent = {
        "id": agent_id,
        "name": _SIGNAL_TO_AGENT_NAME.get(
            signal_category, f"{signal_category.title()} Agent"
        ),
        "signal": signal_category,
        "short_description": _SIGNAL_TO_AGENT_DESC.get(signal_category, ""),
        "tone": "neutral",
        "language": "direct",
        "emphasis": "clear",
        "status": "revealed",
        "revealed_at": _now_iso(),
    }
    agents[agent_id] = agent
    log.info(
        "agent_revealed user=%s agent_id=%s name=%r", user_id, agent_id, agent["name"]
    )
    _save_agents(user_id)
    return agent


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------


class Turn(BaseModel):
    message: str


class AgentUpdate(BaseModel):
    tone: Optional[str] = None
    language: Optional[str] = None
    emphasis: Optional[str] = None


# ---------------------------------------------------------------------------
# Artifact handoff stub
# ---------------------------------------------------------------------------


def _phase1_artifact_handoff_handler(bundle_path: Path) -> bool:
    """
    Phase 1 stub — conservative and honest.
    Returns False to preserve truth-bound artifact state.
    Replace with real host-native attachment logic when ready.
    """
    return False


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/healthz")
def healthz():
    return {
        "ok": True,
        "service": "innerlight_ingress",
        "version": "1.0.0",
        "model_host": MODEL_HOST,
    }


@app.get("/debug")
def debug():
    """WQ-057: Surface resolved_provider for last conversation turn and registry state."""
    return {
        "active_host": _active_host,
        "model_host_env": MODEL_HOST,
        "registry_providers": list(_host_registry.keys()),
        "last_resolved_provider": getattr(
            _runtime_router, "_last_resolved_provider", ""
        ),
        "wiring_errors": _wiring_errors,
    }


@app.get("/agents")
def list_agents(x_user_id: str = Header(default="default")):
    """Return the current agent roster in reveal order."""
    agents_sorted = sorted(
        _user_agents(x_user_id).values(), key=lambda a: a["revealed_at"]
    )
    return {"agents": agents_sorted}


@app.patch("/agents/{agent_id}")
def update_agent(
    agent_id: str, update: AgentUpdate, x_user_id: str = Header(default="default")
):
    """Update tone, language, or emphasis for an agent. Spec: allowed CRUD."""
    agents = _user_agents(x_user_id)
    if agent_id not in agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    agent = agents[agent_id]
    if update.tone is not None:
        agent["tone"] = update.tone.strip()
    if update.language is not None:
        agent["language"] = update.language.strip()
    if update.emphasis is not None:
        agent["emphasis"] = update.emphasis.strip()
    _save_agents(x_user_id)
    log.info("agent_updated user=%s agent_id=%s", x_user_id, agent_id)
    return {"agent": agent}


@app.delete("/agents/{agent_id}")
def delete_agent(agent_id: str, x_user_id: str = Header(default="default")):
    """Delete an agent. Spec: delete is allowed CRUD."""
    agents = _user_agents(x_user_id)
    if agent_id not in agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    del agents[agent_id]
    _save_agents(x_user_id)
    log.info("agent_deleted user=%s agent_id=%s", x_user_id, agent_id)
    return {"deleted": agent_id}


@app.get("/sessions")
def list_sessions(x_user_id: str = Header(default="default")):
    """Return sessions timeline — signal + resolution pairs, newest first."""
    return {"sessions": list(reversed(_user_sessions(x_user_id)))}


@app.get("/state")
def get_state(x_user_id: str = Header(default="default")):
    """Return minimal UI unlock state derived from persisted data.
    No internal runtime data is exposed — only whether agents / sessions
    are non-empty, which drives menu unlock on page load."""
    return {
        "agents_unlocked": len(_user_agents(x_user_id)) > 0,
        "sessions_unlocked": len(_user_sessions(x_user_id)) > 0,
    }


@app.post("/chat")
def chat(turn: Turn, x_user_id: str = Header(default="default")):
    request_id = str(uuid.uuid4())
    started = time.time()

    log.info("request_id=%s user=%s raw_input=%r", request_id, x_user_id, turn.message)

    # Side-channel: run signal engine (read-only) to determine response_type
    # and dominant signal before routing. Does not modify any runtime state.
    prior_signal = _TENANT_PRIOR_SIGNAL.get(x_user_id)
    sig_ctx = _signal_engine.process(turn.message, prior_signal=prior_signal)
    is_resolve = sig_ctx.response_type == "resolve"
    signal_category = (
        sig_ctx.dominant_signal if not sig_ctx.clarification_needed else ""
    )

    # Advance prior_signal for this tenant on the next turn.
    if signal_category:
        _TENANT_PRIOR_SIGNAL[x_user_id] = signal_category

    # WQ-122 — Agent activation authority: write agent_topology into runtime
    # health state before handle_user_turn() so mediation can read it via
    # _resolve_agent_activation(). Authority: OS signal classifier only.
    # Write condition: signal_category matches a revealed agent's signal field
    # AND that agent has status="revealed". Clears to "none" when no match.
    _activation_topology = "none"
    if signal_category:
        for _a in _user_agents(x_user_id).values():
            if _a.get("signal") == signal_category and _a.get("status") == "revealed":
                _activation_topology = signal_category
                break
    if isinstance(_runtime_router.runtime_health_state, dict):
        _runtime_router.runtime_health_state["agent_topology"] = _activation_topology

    # Set thread-local user_id so conversation handlers can resolve
    # per-tenant history without receiving it through the payload dict.
    _tls.current_user_id = x_user_id

    # Dynamic provider routing — select model_host per turn based on response_type.
    # Resolution turns use INNERLIGHT_RESOLUTION_MODEL when set.
    # All other turns use INNERLIGHT_CLARIFICATION_MODEL when set.
    # Falls back to MODEL_HOST (INNERLIGHT_HOST) when the targeted env var is not set.
    if is_resolve and _RESOLUTION_MODEL:
        _turn_model_host = _RESOLUTION_MODEL
    elif not is_resolve and _CLARIFICATION_MODEL:
        _turn_model_host = _CLARIFICATION_MODEL
    else:
        _turn_model_host = MODEL_HOST

    # Route through InnerLight runtime.
    # host identity and surface are set at server startup via env vars.
    # ingress_surface is always "ui" for this FastAPI ingress path.
    response_text = handle_user_turn(
        turn.message,
        artifact_handoff_handler=_phase1_artifact_handoff_handler,
        model_host=_turn_model_host,
        ingress_surface="ui",
    )

    # WQ-053: contamination guard — reject any response that contains internal
    # context block markers before it is returned or persisted. This catches
    # cases where the runtime returns assembled prompt content instead of a
    # model-generated reply (e.g. no_handler path, future regressions).
    if _is_contaminated(response_text):
        log.error(
            "response_contamination_detected request_id=%s user=%s — replacing with fallback",
            request_id,
            x_user_id,
        )
        response_text = _CONTAMINATION_FALLBACK

    # Agent reveal — only on resolution, only when a signal was identified.
    # Agents are revealed progressively; none are preloaded.
    agent_reveal = None
    if is_resolve and signal_category:
        agent = _get_or_reveal_agent(signal_category, x_user_id)
        if agent:
            agent_reveal = {
                "agent_id": agent["id"],
                "agent_name": agent["name"],
                "short_description": agent["short_description"],
            }

    # Sessions — record signal + resolution pair on resolve turns only.
    # No transcript is stored. No internal runtime state is included.
    session_recorded = False
    if is_resolve and signal_category:
        session_entry = {
            "session_id": request_id,
            "signal": signal_category,
            "resolution": response_text,
            "timestamp": _now_iso(),
            "tag": None,
        }
        _user_sessions(x_user_id).append(session_entry)
        _save_sessions(x_user_id)
        session_recorded = True
        log.info(
            "session_recorded session_id=%s signal=%s", request_id, signal_category
        )

    duration_ms = int((time.time() - started) * 1000)
    log.info(
        "request_id=%s duration_ms=%d response_preview=%r agent_reveal=%r",
        request_id,
        duration_ms,
        response_text[:80],
        agent_reveal["agent_name"] if agent_reveal else None,
    )

    return {
        "request_id": request_id,
        "handled_by": "innerlight_ingress",
        "response": response_text,
        "duration_ms": duration_ms,
        "agent_reveal": agent_reveal,
        "session_recorded": session_recorded,
    }


# ---------------------------------------------------------------------------
# Inline UI
# ---------------------------------------------------------------------------

_UI = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>InnerLight</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: monospace; background: #0d0d0d; color: #e0e0e0;
           display: flex; height: 100vh; overflow: hidden; }

    /* ── Sidebar ── */
    #sidebar {
      width: 188px;
      background: #111;
      border-right: 1px solid #1e1e1e;
      display: flex;
      flex-direction: column;
      padding: 28px 0 20px;
      gap: 2px;
      flex-shrink: 0;
    }
    .nav-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 9px 20px;
      cursor: pointer;
      color: #666;
      font-size: 13px;
      border-left: 2px solid transparent;
      transition: color 0.12s, background 0.12s;
      user-select: none;
    }
    .nav-item:hover:not(.dimmed) { color: #b0b0b0; background: #161616; }
    .nav-item.active {
      color: #e0e0e0;
      background: #161616;
      border-left: 2px solid #7eb8f7;
    }
    .nav-item.dimmed { color: #333; cursor: default; pointer-events: none; }
    .nav-icon { font-size: 15px; width: 18px; text-align: center; flex-shrink: 0; }

    /* ── Main ── */
    #main { flex: 1; display: flex; flex-direction: column; overflow: hidden; }

    /* ── Views ── */
    .view { display: none; flex: 1; flex-direction: column; overflow: hidden; }
    .view.active { display: flex; }

    /* ── Home view ── */
    #home-view {
      align-items: center;
      justify-content: center;
      padding: 60px 40px;
      text-align: center;
    }
    #home-view h1 {
      font-size: 28px;
      font-weight: normal;
      color: #e0e0e0;
      margin-bottom: 14px;
      letter-spacing: -0.3px;
      line-height: 1.3;
    }
    #home-view p {
      font-size: 14px;
      color: #666;
      margin-bottom: 40px;
      max-width: 400px;
      line-height: 1.7;
    }
    #get-started {
      background: #152434;
      border: 1px solid #1e3a5f;
      color: #7eb8f7;
      padding: 11px 30px;
      border-radius: 4px;
      cursor: pointer;
      font-family: monospace;
      font-size: 13px;
      letter-spacing: 0.4px;
      transition: background 0.12s, border-color 0.12s;
    }
    #get-started:hover { background: #1c3048; border-color: #2a4a70; }

    /* ── Chat view ── */
    #chat-view { padding: 16px; gap: 10px; }
    #log {
      flex: 1;
      overflow-y: auto;
      border: 1px solid #1e1e1e;
      padding: 12px;
      border-radius: 4px;
      background: #0d0d0d;
    }
    .entry { padding: 5px 0; border-bottom: 1px solid #161616; line-height: 1.6; font-size: 13px; }
    .entry.you   { color: #7eb8f7; }
    .entry.il    { color: #b0e0b0; white-space: pre-wrap; }
    .entry.err   { color: #f78080; }
    .entry.agent { color: #888; font-size: 11px; letter-spacing: 0.5px; padding: 3px 0; }
    #row { display: flex; gap: 8px; flex-shrink: 0; }
    #input {
      flex: 1;
      background: #111;
      border: 1px solid #2a2a2a;
      color: #e0e0e0;
      padding: 9px 12px;
      border-radius: 4px;
      font-family: monospace;
      font-size: 13px;
    }
    #input:focus { outline: none; border-color: #444; }
    #send-btn {
      background: #1a1a1a;
      border: 1px solid #2a2a2a;
      color: #888;
      padding: 9px 18px;
      border-radius: 4px;
      cursor: pointer;
      font-family: monospace;
      font-size: 13px;
      transition: color 0.12s, background 0.12s;
    }
    #send-btn:hover { background: #222; color: #e0e0e0; }

    /* ── Agents view ── */
    #agents-view { padding: 24px; gap: 16px; overflow-y: auto; }
    #agents-header {
      font-size: 13px;
      color: #666;
      border-bottom: 1px solid #1e1e1e;
      padding-bottom: 12px;
      flex-shrink: 0;
    }
    #agents-list {
      display: flex;
      flex-direction: column;
      gap: 12px;
      overflow-y: auto;
    }
    .no-agents {
      color: #444;
      font-size: 13px;
      padding: 20px 0;
    }
    .agent-card {
      background: #111;
      border: 1px solid #1e1e1e;
      border-radius: 4px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .agent-name {
      font-size: 14px;
      color: #e0e0e0;
      font-weight: normal;
    }
    .agent-desc {
      font-size: 12px;
      color: #666;
      line-height: 1.6;
    }
    .agent-fields {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .agent-fields label {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 11px;
      color: #555;
      letter-spacing: 0.4px;
    }
    .agent-field {
      flex: 1;
      background: #0d0d0d;
      border: 1px solid #2a2a2a;
      color: #b0b0b0;
      padding: 5px 8px;
      border-radius: 3px;
      font-family: monospace;
      font-size: 11px;
    }
    .agent-field:focus { outline: none; border-color: #444; }
    .agent-actions {
      display: flex;
      gap: 8px;
    }
    .agent-actions button {
      background: #1a1a1a;
      border: 1px solid #2a2a2a;
      color: #888;
      padding: 5px 14px;
      border-radius: 3px;
      cursor: pointer;
      font-family: monospace;
      font-size: 11px;
      transition: color 0.12s, background 0.12s;
    }
    .agent-actions button:hover { background: #222; color: #e0e0e0; }
    .agent-actions .delete-btn:hover { color: #f78080; }

    /* ── Sessions view ── */
    #sessions-view { padding: 24px; gap: 16px; overflow-y: auto; }
    #sessions-header {
      font-size: 13px;
      color: #666;
      border-bottom: 1px solid #1e1e1e;
      padding-bottom: 12px;
      flex-shrink: 0;
    }
    #sessions-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
      overflow-y: auto;
    }
    .no-sessions {
      color: #444;
      font-size: 13px;
      padding: 20px 0;
    }
    .session-card {
      background: #111;
      border: 1px solid #1e1e1e;
      border-radius: 4px;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .session-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 11px;
      color: #555;
      letter-spacing: 0.4px;
    }
    .session-signal {
      color: #7eb8f7;
      font-size: 11px;
      letter-spacing: 0.5px;
      text-transform: uppercase;
    }
    .session-timestamp { color: #444; }
    .session-tag { color: #666; font-style: italic; }
    .session-resolution {
      font-size: 13px;
      color: #b0e0b0;
      line-height: 1.6;
      white-space: pre-wrap;
    }
  </style>
</head>
<body>
  <nav id="sidebar">
    <div class="nav-item active" id="nav-home">
      <span class="nav-icon">&#8962;</span>
      <span>Home</span>
    </div>
    <div class="nav-item" id="nav-chat">
      <span class="nav-icon">&#128172;</span>
      <span>Chat</span>
    </div>
    <div class="nav-item dimmed" id="nav-agents">
      <span class="nav-icon">&#9671;</span>
      <span>Agents</span>
    </div>
    <div class="nav-item dimmed" id="nav-sessions">
      <span class="nav-icon">&#9711;</span>
      <span>Sessions</span>
    </div>

  </nav>

  <main id="main">
    <div id="home-view" class="view active">
      <h1>A space to think clearly.</h1>
      <p>Bring what&#8217;s on your mind. One thing at a time.</p>
      <button id="get-started">Get Started</button>
    </div>

    <div id="chat-view" class="view">
      <div id="log"></div>
      <div id="row">
        <input id="input" placeholder="What&#8217;s on your mind&#8230;" autocomplete="off" />
        <button id="send-btn">Send</button>
      </div>
    </div>

    <div id="agents-view" class="view">
      <div id="agents-header">Your agents</div>
      <div id="agents-list"></div>
    </div>

    <div id="sessions-view" class="view">
      <div id="sessions-header">Sessions</div>
      <div id="sessions-list"></div>
    </div>
  </main>

  <script>
    const logEl   = document.getElementById("log");
    const inputEl = document.getElementById("input");

    let agentsUnlocked   = false;
    let sessionsUnlocked = false;

    // ── View navigation ──────────────────────────────────────────────────

    function showView(name) {
      document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
      document.getElementById(name + "-view").classList.add("active");
      document.querySelectorAll(".nav-item:not(.dimmed)").forEach(n => n.classList.remove("active"));
      const navEl = document.getElementById("nav-" + name);
      if (navEl) navEl.classList.add("active");
      if (name === "chat") inputEl.focus();
      if (name === "agents") fetchAndRenderAgents();
      if (name === "sessions") fetchAndRenderSessions();
    }

    // ── Agent reveal ─────────────────────────────────────────────────────

    function unlockAgentsMenu() {
      if (agentsUnlocked) return;
      agentsUnlocked = true;
      const navAgents = document.getElementById("nav-agents");
      navAgents.classList.remove("dimmed");
      navAgents.onclick = () => showView("agents");
    }

    function handleAgentReveal(reveal) {
      if (!reveal) return;
      unlockAgentsMenu();
      addEntry("agent", "[ " + reveal.agent_name + " ]");
    }

    // ── Agents view ──────────────────────────────────────────────────────

    async function fetchAndRenderAgents() {
      try {
        const res  = await fetch("/agents");
        const data = await res.json();
        renderAgents(data.agents);
      } catch (err) {
        document.getElementById("agents-list").textContent = "Unable to load agents.";
      }
    }

    function renderAgents(agents) {
      const container = document.getElementById("agents-list");
      container.innerHTML = "";
      if (!agents || agents.length === 0) {
        const empty = document.createElement("div");
        empty.className = "no-agents";
        empty.textContent = "No agents revealed yet. Agents appear after a resolution.";
        container.appendChild(empty);
        return;
      }
      agents.forEach(agent => {
        const card = document.createElement("div");
        card.className = "agent-card";
        card.dataset.id = agent.id;

        card.innerHTML =
          "<div class='agent-name'>" + escHtml(agent.name) + "</div>" +
          "<div class='agent-desc'>" + escHtml(agent.short_description) + "</div>" +
          "<div class='agent-fields'>" +
            "<label>Tone<input class='agent-field' data-field='tone' value='" + escAttr(agent.tone) + "' /></label>" +
            "<label>Language<input class='agent-field' data-field='language' value='" + escAttr(agent.language) + "' /></label>" +
            "<label>Emphasis<input class='agent-field' data-field='emphasis' value='" + escAttr(agent.emphasis) + "' /></label>" +
          "</div>" +
          "<div class='agent-actions'>" +
            "<button onclick='saveAgent(this)'>Save</button>" +
            "<button class='delete-btn' onclick='deleteAgent(this)'>Delete</button>" +
          "</div>";

        container.appendChild(card);
      });
    }

    async function saveAgent(btn) {
      const card = btn.closest(".agent-card");
      const agentId = card.dataset.id;
      const fields = card.querySelectorAll(".agent-field");
      const update = {};
      fields.forEach(f => { update[f.dataset.field] = f.value; });
      try {
        await fetch("/agents/" + agentId, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(update),
        });
        const prev = btn.textContent;
        btn.textContent = "Saved";
        setTimeout(() => { btn.textContent = prev; }, 1500);
      } catch (err) {
        btn.textContent = "Error";
      }
    }

    async function deleteAgent(btn) {
      const card = btn.closest(".agent-card");
      const agentId = card.dataset.id;
      try {
        await fetch("/agents/" + agentId, { method: "DELETE" });
        card.remove();
        // If list is now empty, show empty state
        const container = document.getElementById("agents-list");
        if (container.children.length === 0) {
          const empty = document.createElement("div");
          empty.className = "no-agents";
          empty.textContent = "No agents revealed yet. Agents appear after a resolution.";
          container.appendChild(empty);
        }
      } catch (err) {
        btn.textContent = "Error";
      }
    }

    // ── Sessions view ─────────────────────────────────────────────────────

    function unlockSessionsMenu() {
      if (sessionsUnlocked) return;
      sessionsUnlocked = true;
      const navSessions = document.getElementById("nav-sessions");
      navSessions.classList.remove("dimmed");
      navSessions.onclick = () => showView("sessions");
    }

    async function fetchAndRenderSessions() {
      try {
        const res  = await fetch("/sessions");
        const data = await res.json();
        renderSessions(data.sessions);
      } catch (err) {
        document.getElementById("sessions-list").textContent = "Unable to load sessions.";
      }
    }

    function renderSessions(sessions) {
      const container = document.getElementById("sessions-list");
      container.innerHTML = "";
      if (!sessions || sessions.length === 0) {
        const empty = document.createElement("div");
        empty.className = "no-sessions";
        empty.textContent = "No sessions yet. Sessions appear after a resolution.";
        container.appendChild(empty);
        return;
      }
      sessions.forEach(s => {
        const card = document.createElement("div");
        card.className = "session-card";

        const ts = s.timestamp ? s.timestamp.replace("T", " ").replace("+00:00", " UTC") : "";
        const tagHtml = s.tag
          ? "<span class='session-tag'>" + escHtml(s.tag) + "</span>"
          : "";

        card.innerHTML =
          "<div class='session-meta'>" +
            "<span class='session-signal'>" + escHtml(s.signal) + "</span>" +
            "<span class='session-timestamp'>" + escHtml(ts) + "</span>" +
            tagHtml +
          "</div>" +
          "<div class='session-resolution'>" + escHtml(s.resolution) + "</div>";

        container.appendChild(card);
      });
    }

    // ── Chat ─────────────────────────────────────────────────────────────

    function addEntry(cls, text) {
      const div = document.createElement("div");
      div.className = "entry " + cls;
      div.textContent = text;
      logEl.appendChild(div);
      logEl.scrollTop = logEl.scrollHeight;
    }

    async function send() {
      const text = inputEl.value.trim();
      if (!text) return;
      inputEl.value = "";
      addEntry("you", "> " + text);
      try {
        const res  = await fetch("/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text }),
        });
        const data = await res.json();
        addEntry("il", data.response);
        if (data.agent_reveal) {
          handleAgentReveal(data.agent_reveal);
        }
        if (data.session_recorded) {
          unlockSessionsMenu();
        }
      } catch (err) {
        addEntry("err", "error: " + err.message);
      }
    }

    // ── Utilities ────────────────────────────────────────────────────────

    function escHtml(s) {
      return String(s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function escAttr(s) {
      return String(s).replace(/'/g, "&#39;").replace(/"/g, "&quot;");
    }

    document.getElementById("nav-home").addEventListener("click", () => showView("home"));
    document.getElementById("nav-chat").addEventListener("click", () => showView("chat"));
    document.getElementById("get-started").addEventListener("click", () => showView("chat"));
    document.getElementById("send-btn").addEventListener("click", send);
    inputEl.addEventListener("keydown", e => { if (e.key === "Enter") send(); });

    // ── Startup state restore ──────────────────────────────────────────────
    // Restores menu unlock states from persisted data without exposing
    // internal runtime state to the UI.

    async function initState() {
      try {
        const res  = await fetch("/state");
        const data = await res.json();
        if (data.agents_unlocked)   unlockAgentsMenu();
        if (data.sessions_unlocked) unlockSessionsMenu();
      } catch (_) {
        // Non-blocking — continue silently if endpoint unavailable.
      }
    }

    document.addEventListener("DOMContentLoaded", initState);
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def ui():
    dist_index = REPO_ROOT / "ui" / "dist" / "index.html"
    if dist_index.exists():
        return HTMLResponse(content=dist_index.read_text())
    return HTMLResponse(content=_UI)  # fallback to inline UI


@app.get("/{full_path:path}", response_class=HTMLResponse)
def spa_fallback(full_path: str):
    dist_index = REPO_ROOT / "ui" / "dist" / "index.html"
    if dist_index.exists():
        return FileResponse(dist_index)
    raise HTTPException(status_code=404)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server.main:app", host="127.0.0.1", port=8010, reload=True)
