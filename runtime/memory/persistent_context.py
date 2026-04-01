"""
InnerLight — Persistent Context (Tier 4)

Semantic continuity layer. Stores and retrieves durable semantic facts across sessions.

Introduced by WQ-046. This module is the sole owner of persistent_context.md and
persistent_context_meta.json. Do not read or write these files from any other module.

Write semantics (v1):
    Append-only. Facts are never automatically replaced or upgraded.
    A fact with changed content is a new fact (new hash → new fact_id).
    Stale or superseded facts are retired by human pruning (block deletion).
    Upgrade semantics deferred to v2 (would require a separate stable topic_key).

Dedup:
    fact_id = sha256(normalized text).
    Normalization: trim whitespace, lowercase, collapse multiple spaces to one.
    Duplicate fact_ids are silently skipped.

File locations (path resolution mirrors Tier 3 in memory_store.py):
    $INNERLIGHT_ROOT/runtime_state/memory/persistent_context.md     (if env var set)
    <project_root>/runtime_state/memory/persistent_context.md        (fallback)

    $INNERLIGHT_ROOT/runtime_state/memory/persistent_context_meta.json
    <project_root>/runtime_state/memory/persistent_context_meta.json

Authority: canonical/schemas/memory_tier_definitions.md — Tier 4 definition.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Path resolution — mirrors Tier 3 (memory_store.py) pattern.
# ---------------------------------------------------------------------------
_RUNTIME_STATE: Path = (
    Path(os.environ["INNERLIGHT_ROOT"]) / "runtime_state" / "memory"
    if "INNERLIGHT_ROOT" in os.environ
    else Path(__file__).resolve().parents[2] / "runtime_state" / "memory"
)

_CONTEXT_FILE: Path = _RUNTIME_STATE / "persistent_context.md"
_META_FILE: Path = _RUNTIME_STATE / "persistent_context_meta.json"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _normalize(text: str) -> str:
    """Normalize fact text for stable dedup hashing.

    Rules (locked by WQ-046):
        - trim whitespace
        - lowercase
        - collapse multiple spaces to one
    """
    text = text.strip()
    text = text.lower()
    text = re.sub(r" +", " ", text)
    return text


def _fact_id(text: str) -> str:
    """sha256 of normalized fact text — stable fact identity."""
    return hashlib.sha256(_normalize(text).encode()).hexdigest()


def _parse_blocks() -> list[dict[str, Any]]:
    """Parse persistent_context.md into a list of fact dicts.

    Each block has the format:
        ---
        fact_id: <hash>
        extracted_at: <ISO 8601>
        source_session: <session_id>
        ---
        <human-readable fact text>

    Returns list of dicts: {fact_id, extracted_at, source_session, text}.
    Malformed blocks are skipped silently.
    """
    if not _CONTEXT_FILE.exists():
        return []

    try:
        content = _CONTEXT_FILE.read_text(encoding="utf-8")
    except Exception:
        return []

    blocks: list[dict[str, Any]] = []
    # Split on YAML frontmatter delimiters (lines containing only ---)
    raw_parts = re.split(r"(?m)^---\s*$", content)
    # raw_parts: ["", "fact_id: ...\n...", "fact text\n", "fact_id: ...\n...", ...]
    # Blocks come in pairs: (frontmatter, content) starting at index 1
    i = 1
    while i + 1 < len(raw_parts):
        frontmatter = raw_parts[i]
        fact_text = raw_parts[i + 1].strip()
        i += 2
        if not frontmatter.strip() or not fact_text:
            continue
        meta: dict[str, Any] = {}
        for line in frontmatter.strip().splitlines():
            if ":" in line:
                key, _, val = line.partition(":")
                meta[key.strip()] = val.strip()
        if not meta.get("fact_id"):
            continue
        blocks.append(
            {
                "fact_id": meta.get("fact_id", ""),
                "extracted_at": meta.get("extracted_at", ""),
                "source_session": meta.get("source_session", ""),
                "text": fact_text,
            }
        )
    return blocks


def _existing_fact_ids() -> set[str]:
    """Return the set of all fact_ids currently in persistent_context.md."""
    return {b["fact_id"] for b in _parse_blocks()}


def _append_block(text: str, fid: str, source_session: str) -> None:
    """Append a single fact block to persistent_context.md."""
    _CONTEXT_FILE.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    block = (
        "---\n"
        f"fact_id: {fid}\n"
        f"extracted_at: {now}\n"
        f"source_session: {source_session}\n"
        "---\n"
        f"{text}\n"
    )
    with _CONTEXT_FILE.open("a", encoding="utf-8") as f:
        f.write(block)


def _load_meta() -> dict[str, Any]:
    """Load persistent context metadata from disk. Returns {} on any failure."""
    if not _META_FILE.exists():
        return {}
    try:
        return json.loads(_META_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_meta(data: dict[str, Any]) -> None:
    """Persist metadata to disk. Failure is non-fatal."""
    try:
        _META_FILE.parent.mkdir(parents=True, exist_ok=True)
        _META_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def write_fact(text: str, source_session: str) -> bool:
    """Write a new semantic fact to persistent_context.md.

    Normalizes the text, computes fact_id, and appends a YAML-frontmatter
    block if the fact is not already present (dedup by fact_id).

    Args:
        text:           Human-readable fact text.
        source_session: Session ID for provenance tracking.

    Returns:
        True if the fact was written (new).
        False if it was a duplicate and was silently skipped.
    """
    if not text or not text.strip():
        return False

    fid = _fact_id(text)
    if fid in _existing_fact_ids():
        return False

    _append_block(text.strip(), fid, source_session)

    meta = _load_meta()
    meta["last_extraction_at"] = datetime.now(timezone.utc).isoformat()
    meta["last_extracted_session"] = source_session
    _save_meta(meta)

    return True


def read_facts(max_n: int = 10) -> list[str]:
    """Return up to max_n most recent fact texts for session-start injection.

    Returns the last max_n facts in insertion order (oldest to newest within
    the cap). Provides recency bias while respecting the injection cap.

    This is the only path for persistent context injection into the model.
    Do not read persistent_context.md directly from injection paths.

    Args:
        max_n: Maximum number of facts to return. Default 10 (v1 cap).

    Returns:
        List of human-readable fact strings. Empty list if no facts exist.
    """
    blocks = _parse_blocks()
    recent = blocks[-max_n:] if len(blocks) > max_n else blocks
    return [b["text"] for b in recent]


def was_session_extracted(session_id: str) -> bool:
    """Check whether extraction has already been run for the given session.

    Prevents double-extraction of the same session via last_extracted_session
    tracking in persistent_context_meta.json.

    Args:
        session_id: The session ID to check.

    Returns:
        True if this session has already been extracted; False otherwise.
    """
    meta = _load_meta()
    return meta.get("last_extracted_session") == session_id


def get_metadata() -> dict[str, Any]:
    """Return persistent context metadata for the /debug surface.

    Returns:
        Dict with:
            fact_count:         Number of facts currently in persistent_context.md.
            last_extraction_at: ISO 8601 timestamp of last write, or None.

    Note: This is the only persistent context surface exposed via /debug.
    No fact content is exposed through this function.
    """
    blocks = _parse_blocks()
    meta = _load_meta()
    return {
        "fact_count": len(blocks),
        "last_extraction_at": meta.get("last_extraction_at") or None,
    }
