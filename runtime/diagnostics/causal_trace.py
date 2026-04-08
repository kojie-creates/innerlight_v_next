"""
Causal trace emitter — WQ-198.

In-memory, per-turn trace layer for agent-layer transitions.
Schema authority: canonical/governance/causal_trace_schema.md
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Section 2 — Failure cause labels (closed taxonomy)
# ---------------------------------------------------------------------------
ROUTING_MISS = "routing_miss"
GATE_REJECTION = "gate_rejection"
MISSING_OWNER = "missing_owner"
INVALID_HANDOFF_PACKET = "invalid_handoff_packet"
VERIFIER_FAILURE = "verifier_failure"
TOOL_EXECUTION_FAILURE = "tool_execution_failure"
OUTCOME_BOUNDARY_FAILURE = "outcome_boundary_failure"
DISPATCH_CHOKE = "dispatch_choke"
ATTESTATION_FAILURE = "attestation_failure"

FAILURE_CAUSES = frozenset({
    ROUTING_MISS,
    GATE_REJECTION,
    MISSING_OWNER,
    INVALID_HANDOFF_PACKET,
    VERIFIER_FAILURE,
    TOOL_EXECUTION_FAILURE,
    OUTCOME_BOUNDARY_FAILURE,
    DISPATCH_CHOKE,
    ATTESTATION_FAILURE,
})

# ---------------------------------------------------------------------------
# Section 1.2 — Event type constants
# ---------------------------------------------------------------------------
INGRESS_EVENT = "ingress_event"
ROUTING_DECISION = "routing_decision"
GATE_EVALUATION = "gate_evaluation"
OWNERSHIP_STATE = "ownership_state"
HANDOFF_PACKET_MUTATION = "handoff_packet_mutation"
EXECUTION_ATTEMPT = "execution_attempt"
VERIFIER_RESULT = "verifier_result"
OUTCOME_BOUNDARY_VERDICT = "outcome_boundary_verdict"
RECOVERY_ACTION = "recovery_action"

EVENT_TYPES = frozenset({
    INGRESS_EVENT,
    ROUTING_DECISION,
    GATE_EVALUATION,
    OWNERSHIP_STATE,
    HANDOFF_PACKET_MUTATION,
    EXECUTION_ATTEMPT,
    VERIFIER_RESULT,
    OUTCOME_BOUNDARY_VERDICT,
    RECOVERY_ACTION,
})

# ---------------------------------------------------------------------------
# Section 1.1 — TraceEvent record
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TraceEvent:
    trace_id: str
    turn_number: int
    sequence: int
    timestamp: str
    event_type: str
    actor: str
    input_state: dict
    output_state: dict
    verdict: str
    cause: str | None


# ---------------------------------------------------------------------------
# TraceEmitter — append-only, in-memory, per-turn
# ---------------------------------------------------------------------------

class TraceEmitter:
    """Collects trace events for a single turn. Reset between turns."""

    def __init__(self) -> None:
        self._events: list[TraceEvent] = []
        self._sequence: int = 0

    def emit(
        self,
        event_type: str,
        actor: str,
        input_state: dict,
        output_state: dict,
        verdict: str,
        cause: str | None = None,
        turn_number: int = 0,
    ) -> TraceEvent:
        self._sequence += 1
        event = TraceEvent(
            trace_id=f"trace_{turn_number}_{self._sequence}",
            turn_number=turn_number,
            sequence=self._sequence,
            timestamp=datetime.now(timezone.utc).isoformat(),
            event_type=event_type,
            actor=actor,
            input_state=dict(input_state),
            output_state=dict(output_state),
            verdict=verdict,
            cause=cause,
        )
        self._events.append(event)
        return event

    def get_trace(self) -> list[TraceEvent]:
        return list(self._events)

    def get_first_failure(self) -> TraceEvent | None:
        for event in self._events:
            if event.verdict != "pass":
                return event
        return None

    def reset(self) -> None:
        self._events.clear()
        self._sequence = 0
