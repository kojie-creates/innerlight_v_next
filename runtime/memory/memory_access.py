"""
InnerLight — Memory Access

Access control layer over memory_retrieval. Enforces tier boundaries and
access constraints defined in canonical/schemas/memory_tier_definitions.md.

This module is the governed entry point for retrieval in injection-context use.
Callers that need boundary-safe retrieval must use bounded_query(), not
memory_retrieval.query() directly.

Tier 2 Injection Boundary:
    Kernel injection is capped at 20 events (read_all(n=20) default).
    Retrieval results used in injection context must pass through
    bounded_query() to enforce this cap and prevent bypass.

Authority: canonical/schemas/memory_tier_definitions.md — Tier 2 constraints.
"""

from __future__ import annotations

from typing import Any

from . import memory_retrieval

# Tier 2 injection cap — declared in canonical/schemas/memory_tier_definitions.md.
# Do not change this value without an explicit governance decision.
# Matches the read_all(n=20) default enforced in host_router._handle_general_conversation().
TIER_2_INJECTION_CAP: int = 20


def bounded_query(
    *,
    who: str | None = None,
    where: str | None = None,
    how: str | None = None,
    when_from: str | None = None,
    when_to: str | None = None,
) -> list[dict[str, Any]]:
    """
    Boundary-enforced retrieval for injection-context use.

    Wraps memory_retrieval.query() and hard-caps results at TIER_2_INJECTION_CAP.
    The cap is not caller-configurable — it is enforced by this layer to ensure
    the Tier 2 injection boundary cannot be bypassed via the retrieval path.

    Use this function whenever retrieval results may be used in kernel injection
    context (Tier 2). Do not call memory_retrieval.query() directly from
    injection paths.

    Args:
        who:       Agent name to match (membership in event's who list).
        where:     Substring match against event's where field.
        how:       Substring match against event's how field.
        when_from: ISO 8601 lower bound (inclusive).
        when_to:   ISO 8601 upper bound (inclusive).

    Returns:
        List of matching memory_event dicts, capped at TIER_2_INJECTION_CAP (20),
        in chronological order (oldest first). Empty list if no events match.
    """
    return memory_retrieval.query(
        who=who,
        where=where,
        how=how,
        when_from=when_from,
        when_to=when_to,
        limit=TIER_2_INJECTION_CAP,
    )
