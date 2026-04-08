"""Tests for WQ-198 causal trace emitter."""
from __future__ import annotations

import pytest

from runtime.diagnostics.causal_trace import (
    TraceEvent,
    TraceEmitter,
    ROUTING_MISS,
    GATE_REJECTION,
    MISSING_OWNER,
    INVALID_HANDOFF_PACKET,
    VERIFIER_FAILURE,
    TOOL_EXECUTION_FAILURE,
    OUTCOME_BOUNDARY_FAILURE,
    DISPATCH_CHOKE,
    ATTESTATION_FAILURE,
    FAILURE_CAUSES,
    INGRESS_EVENT,
    ROUTING_DECISION,
    GATE_EVALUATION,
    OWNERSHIP_STATE,
    HANDOFF_PACKET_MUTATION,
    EXECUTION_ATTEMPT,
    VERIFIER_RESULT,
    OUTCOME_BOUNDARY_VERDICT,
    EVENT_TYPES,
)


def test_trace_event_creation_all_fields():
    """TraceEvent frozen dataclass carries all 10 fields."""
    ev = TraceEvent(
        trace_id="trace_1_1",
        turn_number=1,
        sequence=1,
        timestamp="2026-04-07T00:00:00+00:00",
        event_type=INGRESS_EVENT,
        actor="entrypoint",
        input_state={"ingress_surface": "ui"},
        output_state={"resolved_host": "default"},
        verdict="pass",
        cause=None,
    )
    assert ev.trace_id == "trace_1_1"
    assert ev.turn_number == 1
    assert ev.sequence == 1
    assert ev.event_type == INGRESS_EVENT
    assert ev.actor == "entrypoint"
    assert ev.input_state == {"ingress_surface": "ui"}
    assert ev.output_state == {"resolved_host": "default"}
    assert ev.verdict == "pass"
    assert ev.cause is None


def test_trace_event_is_frozen():
    ev = TraceEvent(
        trace_id="t", turn_number=0, sequence=1, timestamp="x",
        event_type="ingress_event", actor="a", input_state={},
        output_state={}, verdict="pass", cause=None,
    )
    with pytest.raises(AttributeError):
        ev.verdict = "block"  # type: ignore[misc]


def test_emit_auto_increments_sequence():
    """emit() produces monotonically increasing sequence 1, 2, 3."""
    emitter = TraceEmitter()
    e1 = emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    e2 = emitter.emit(ROUTING_DECISION, "router", {}, {}, "pass")
    e3 = emitter.emit(GATE_EVALUATION, "gate", {}, {}, "block", cause=GATE_REJECTION)
    assert e1.sequence == 1
    assert e2.sequence == 2
    assert e3.sequence == 3


def test_emit_auto_generates_trace_id():
    emitter = TraceEmitter()
    ev = emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass", turn_number=5)
    assert ev.trace_id == "trace_5_1"


def test_emit_timestamp_is_iso8601():
    emitter = TraceEmitter()
    ev = emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    # Should parse as ISO8601 without error
    from datetime import datetime
    datetime.fromisoformat(ev.timestamp)


def test_get_trace_returns_ordered_list():
    emitter = TraceEmitter()
    emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    emitter.emit(ROUTING_DECISION, "router", {}, {}, "pass")
    trace = emitter.get_trace()
    assert len(trace) == 2
    assert trace[0].sequence == 1
    assert trace[1].sequence == 2


def test_get_first_failure_returns_first_non_pass():
    emitter = TraceEmitter()
    emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    emitter.emit(GATE_EVALUATION, "gate", {}, {}, "block", cause=GATE_REJECTION)
    emitter.emit(EXECUTION_ATTEMPT, "dispatcher", {}, {}, "error", cause=DISPATCH_CHOKE)
    failure = emitter.get_first_failure()
    assert failure is not None
    assert failure.sequence == 2
    assert failure.cause == GATE_REJECTION


def test_get_first_failure_returns_none_when_all_pass():
    emitter = TraceEmitter()
    emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    emitter.emit(ROUTING_DECISION, "router", {}, {}, "pass")
    assert emitter.get_first_failure() is None


def test_get_first_failure_empty_trace():
    emitter = TraceEmitter()
    assert emitter.get_first_failure() is None


def test_reset_clears_events_and_sequence():
    emitter = TraceEmitter()
    emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    emitter.emit(ROUTING_DECISION, "router", {}, {}, "pass")
    assert len(emitter.get_trace()) == 2

    emitter.reset()
    assert len(emitter.get_trace()) == 0

    ev = emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    assert ev.sequence == 1


def test_failure_cause_constants_match_section2_taxonomy():
    """All 9 cause labels from section 2 are present."""
    expected = {
        "routing_miss",
        "gate_rejection",
        "missing_owner",
        "invalid_handoff_packet",
        "verifier_failure",
        "tool_execution_failure",
        "outcome_boundary_failure",
        "dispatch_choke",
        "attestation_failure",
    }
    assert FAILURE_CAUSES == expected


def test_event_type_constants_match_section12():
    """All 8 event types from section 1.2 are present."""
    expected = {
        "ingress_event",
        "routing_decision",
        "gate_evaluation",
        "ownership_state",
        "handoff_packet_mutation",
        "execution_attempt",
        "verifier_result",
        "outcome_boundary_verdict",
        "recovery_action",
    }
    assert EVENT_TYPES == expected


def test_get_trace_returns_copy():
    """get_trace returns a copy, not the internal list."""
    emitter = TraceEmitter()
    emitter.emit(INGRESS_EVENT, "entrypoint", {}, {}, "pass")
    trace = emitter.get_trace()
    trace.clear()
    assert len(emitter.get_trace()) == 1
