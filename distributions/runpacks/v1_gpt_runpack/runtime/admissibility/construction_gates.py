"""
WQ-120 — Formation-Time Construction Gates
WQ-125 — Existence gating across all state construction paths (extended)

Construction gates for influence-bearing state (candidate_state, memory_events,
work_queue items, derived_artifacts).

Enforces:
  - §3 (required fields) and §4 (typed failure modes) of formation_admissibility_contract.md
  - §3.1–§3.4 of global_state_classification_schema.md (WQ-123) — per-class existence gating
  - §1 of pre_existence_admissibility_invariant.md (WQ-122) — pre-existence rule
  - §6 of non_authoritative_elimination.md (WQ-124) — binary authority for influence-bearing state

Construction failure is immediate — no partial objects, no auto-fill, no deferral.
Missing admissibility structure is unconstructable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class ConstructionResult:
    """
    Typed result of a construction gate evaluation.

    Fields:
        ok: True if construction succeeded; False if failed.
        failure_type: Named failure mode from §4 of formation_admissibility_contract.md.
                      None if ok=True.
        missing_fields: List of required fields that were absent.
                        Empty list if ok=True.
        detail: Additional context about the failure (optional).
    """
    ok: bool
    failure_type: Optional[str] = None
    missing_fields: List[str] = None
    detail: Optional[str] = None

    def __post_init__(self) -> None:
        # Ensure missing_fields is always a list, never None
        if self.missing_fields is None:
            object.__setattr__(self, "missing_fields", [])


# Typed failure constants — formation_admissibility_contract.md §4 (WQ-120)
MISSING_ADMISSIBILITY_FIELD = "MISSING_ADMISSIBILITY_FIELD"
MISSING_AUTHORITY_CLASS = "MISSING_AUTHORITY_CLASS"
MISSING_SOURCE_GROUNDING = "MISSING_SOURCE_GROUNDING"
BROKEN_PROVENANCE_CHAIN = "BROKEN_PROVENANCE_CHAIN"
STALE_FORMATION_INPUT = "STALE_FORMATION_INPUT"
IMPLICIT_AUTHORITY = "IMPLICIT_AUTHORITY"
NON_AUTHORITATIVE_PROMOTION = "NON_AUTHORITATIVE_PROMOTION"
UNCONSTRUCTABLE_OPEN_ITEM = "UNCONSTRUCTABLE_OPEN_ITEM"
UNCONSTRUCTABLE_MEMORY_EVENT = "UNCONSTRUCTABLE_MEMORY_EVENT"

# Additional failure constants — global_state_classification_schema.md §4 (WQ-123)
MISSING_ADMISSIBILITY_CLASS = "MISSING_ADMISSIBILITY_CLASS"
UNKNOWN_ADMISSIBILITY_CLASS = "UNKNOWN_ADMISSIBILITY_CLASS"
MISSING_AUTHORITY_BINDING = "MISSING_AUTHORITY_BINDING"
MISSING_SOURCE_PROVENANCE = "MISSING_SOURCE_PROVENANCE"
PARTIAL_CONSTRUCTION_REJECTED = "PARTIAL_CONSTRUCTION_REJECTED"
MISSING_FRESHNESS_MARKER = "MISSING_FRESHNESS_MARKER"

# Memory-specific failure constants — WQ-123 §3.2
INADMISSIBLE_TURN_MEMORY_WRITE = "INADMISSIBLE_TURN_MEMORY_WRITE"
NON_CANONICAL_MEMORY_SOURCE = "NON_CANONICAL_MEMORY_SOURCE"
MISSING_MEMORY_EVENT_FIELD = "MISSING_MEMORY_EVENT_FIELD"

# Derived artifact failure constants — WQ-123 §3.4
UNCONSTRUCTABLE_DERIVED_ARTIFACT = "UNCONSTRUCTABLE_DERIVED_ARTIFACT"

# Enumerated constructable admissibility classes — WQ-123 §2
CONSTRUCTABLE_CLASSES = {
    "constructable-authoritative",
    "constructable-non-authoritative",
    "draft",
    "speculative",
}

# Classes valid for influence-bearing state — WQ-124 §6 (binary authority)
INFLUENCE_BEARING_CLASSES = {
    "constructable-authoritative",
}


class CandidateConstructionGate:
    """
    Validates required fields from §3.1 of formation_admissibility_contract.md
    before a candidate dict is accepted.

    A candidate_state cannot be instantiated unless it carries all required fields:
      - candidate_admissibility.provenance.source_id
      - candidate_admissibility.provenance.authority_class
      - candidate_admissibility.provenance.produced_at
      - candidate_admissibility.provenance.canonical_state_at
      - candidate_admissibility.provenance.provenance_chain
      - candidate_admissibility.authority_context
      - candidate_admissibility.source_artifacts
      - candidate_admissibility.freshness_marker
      - candidate_admissibility.admissibility_class

    Returns a typed ConstructionResult. Never auto-fills missing fields.
    """

    def validate(self, candidate: Dict[str, Any]) -> ConstructionResult:
        """
        Validate a candidate dict for construction-time admissibility.

        Args:
            candidate: A dict that may represent a candidate_state.

        Returns:
            ConstructionResult with ok=True if valid, or typed failure if not.
        """
        if not isinstance(candidate, dict):
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_ADMISSIBILITY_FIELD,
                missing_fields=["<candidate must be a dict>"],
                detail="candidate is not a dict"
            )

        # Extract candidate_admissibility object
        admissibility = candidate.get("candidate_admissibility")
        if not admissibility or not isinstance(admissibility, dict):
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_ADMISSIBILITY_FIELD,
                missing_fields=["candidate_admissibility"],
                detail="candidate_admissibility is missing or not a dict"
            )

        # Validate provenance substructure
        provenance = admissibility.get("provenance")
        if not provenance or not isinstance(provenance, dict):
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_ADMISSIBILITY_FIELD,
                missing_fields=["candidate_admissibility.provenance"],
                detail="provenance is missing or not a dict"
            )

        missing_fields: List[str] = []

        # Check provenance required fields
        provenance_required = [
            "source_id",
            "authority_class",
            "produced_at",
            "canonical_state_at",
            "provenance_chain"
        ]
        for field in provenance_required:
            if field not in provenance or provenance[field] is None:
                missing_fields.append(f"candidate_admissibility.provenance.{field}")

        # Check authority_class specifically
        if not provenance.get("authority_class"):
            if "candidate_admissibility.provenance.authority_class" not in missing_fields:
                missing_fields.append("candidate_admissibility.provenance.authority_class")
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_AUTHORITY_CLASS,
                missing_fields=missing_fields,
                detail="authority_class is required to classify the candidate"
            )

        # Check other admissibility fields
        # Note on freshness_marker: This gate enforces field presence only.
        # Full staleness validation (comparing against current canonical state identifier)
        # is a runtime concern requiring access to live canonical state, which is not
        # available at static gate construction time. Staleness checks belong to the
        # runtime admissibility verifier, not the construction gate.
        admissibility_required = [
            "authority_context",
            "source_artifacts",
            "freshness_marker",
            "admissibility_class"
        ]
        for field in admissibility_required:
            if field not in admissibility or admissibility[field] is None:
                missing_fields.append(f"candidate_admissibility.{field}")

        # Check source_artifacts for grounding
        source_artifacts = admissibility.get("source_artifacts")
        if not source_artifacts:
            if "candidate_admissibility.source_artifacts" not in missing_fields:
                missing_fields.append("candidate_admissibility.source_artifacts")
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_SOURCE_GROUNDING,
                missing_fields=missing_fields,
                detail="source_artifacts is empty or missing — candidate has no source grounding"
            )

        if missing_fields:
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_ADMISSIBILITY_FIELD,
                missing_fields=missing_fields,
                detail=f"{len(missing_fields)} required admissibility fields are missing"
            )

        # Validate admissibility_class is one of the enumerated constructable classes (WQ-123 §2)
        admissibility_class = admissibility.get("admissibility_class")
        if not admissibility_class:
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_ADMISSIBILITY_CLASS,
                missing_fields=["candidate_admissibility.admissibility_class"],
                detail="admissibility_class is required — all state objects must declare their class"
            )
        if admissibility_class not in CONSTRUCTABLE_CLASSES:
            return ConstructionResult(
                ok=False,
                failure_type=UNKNOWN_ADMISSIBILITY_CLASS,
                missing_fields=["candidate_admissibility.admissibility_class"],
                detail=f"admissibility_class '{admissibility_class}' is not a constructable class"
            )

        return ConstructionResult(ok=True)


class MemoryEventConstructionGate:
    """
    Validates memory_admissibility_marker fields before a memory event can be
    routed to an influential tier (Tier 1/3/4).

    From §3.2 of formation_admissibility_contract.md, required fields:
      - memory_admissibility_marker.admissible (bool)
      - memory_admissibility_marker.source_turn_id (string)
      - memory_admissibility_marker.admitted_at (ISO8601)
      - memory_admissibility_marker.authority_class (string)

    A memory event missing this marker that is routed to an influential tier
    is unconstructable. It must not enter Tier 1, Tier 3, or Tier 4.

    Returns a typed ConstructionResult.
    """

    def validate(self, memory_event: Dict[str, Any]) -> ConstructionResult:
        """
        Validate a memory event for influential-tier construction.

        Args:
            memory_event: A dict that may represent a memory_event.

        Returns:
            ConstructionResult with ok=True if valid, or typed failure if not.
        """
        if not isinstance(memory_event, dict):
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_MEMORY_EVENT,
                missing_fields=["<memory_event must be a dict>"],
                detail="memory_event is not a dict"
            )

        # Extract memory_admissibility_marker
        marker = memory_event.get("memory_admissibility_marker")
        if not marker or not isinstance(marker, dict):
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_MEMORY_EVENT,
                missing_fields=["memory_admissibility_marker"],
                detail="memory_admissibility_marker is missing or not a dict — cannot route to influential tier"
            )

        missing_fields: List[str] = []

        # WQ-123 §3.2: admissible must be True — check this first so the failure
        # type is INADMISSIBLE_TURN_MEMORY_WRITE (not the generic missing-field type)
        # when admissible is present but False or None.
        admissible_value = marker.get("admissible")
        if admissible_value is None and "admissible" not in marker:
            missing_fields.append("memory_admissibility_marker.admissible")
        elif admissible_value is not True:
            return ConstructionResult(
                ok=False,
                failure_type=INADMISSIBLE_TURN_MEMORY_WRITE,
                missing_fields=["memory_admissibility_marker.admissible"],
                detail=(
                    "memory event cannot be written from a non-admissible turn — "
                    "memory_admissibility_marker.admissible must be True"
                )
            )

        # Check remaining required marker fields
        marker_required = [
            "source_turn_id",
            "admitted_at",
            "authority_class"
        ]
        for field in marker_required:
            if field not in marker or marker[field] is None:
                missing_fields.append(f"memory_admissibility_marker.{field}")

        if missing_fields:
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_MEMORY_EVENT,
                missing_fields=missing_fields,
                detail=f"memory event missing {len(missing_fields)} required marker fields"
            )

        # WQ-123 §3.2: authority_class must be "canonical" for memory events
        if marker.get("authority_class") != "canonical":
            return ConstructionResult(
                ok=False,
                failure_type=NON_CANONICAL_MEMORY_SOURCE,
                missing_fields=["memory_admissibility_marker.authority_class"],
                detail=(
                    f"memory event authority_class must be 'canonical'; "
                    f"got '{marker.get('authority_class')}'"
                )
            )

        # WQ-123 §3.2: check required memory event body fields
        body_required = ["what", "when", "why", "who", "where", "how"]
        missing_body: List[str] = []
        for field in body_required:
            value = memory_event.get(field)
            if value is None or (isinstance(value, (str, list)) and len(value) == 0):
                missing_body.append(field)
        if missing_body:
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_MEMORY_EVENT_FIELD,
                missing_fields=missing_body,
                detail=f"memory event missing required body fields: {missing_body}"
            )

        return ConstructionResult(ok=True)


class QueueItemConstructionGate:
    """
    Validates required fields from §3.3 of formation_admissibility_contract.md
    and §1 of work_queue_item_schema.md before a queue item can be set to
    `status: open`.

    Required fields for open items:
      - source (string, non-speculative)
      - date (ISO8601)
      - priority (P0|P1|P2|P3)
      - signal (canonical signal type)
      - primary_owner (string, defined role)
      - goal (string, bounded objective)
      - success_criteria (string[], observable conditions)
      - constraints (string[], actionable rules)
      - admissibility_basis (string, traceable to source)

    Items missing any of these fields cannot be assigned `status: open`.
    Structurally incomplete items are drafts only.

    Returns a typed ConstructionResult.
    """

    # Canonical signal types from work_queue_item_schema.md §1.3
    CANONICAL_SIGNALS = {
        "structural_design",
        "implementation",
        "validation"
    }

    def validate(self, queue_item: Dict[str, Any]) -> ConstructionResult:
        """
        Validate a queue item for open-state construction.

        Args:
            queue_item: A dict that may represent a work_queue_item.

        Returns:
            ConstructionResult with ok=True if valid, or typed failure if not.
        """
        if not isinstance(queue_item, dict):
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_OPEN_ITEM,
                missing_fields=["<queue_item must be a dict>"],
                detail="queue_item is not a dict"
            )

        missing_fields: List[str] = []

        # Core required fields from §3.3 and §1
        # Check at root level since queue items are flat structures
        required_fields = [
            "source",
            "date",
            "priority",
            "signal",
            "primary_owner",
            "goal",
            "success_criteria",
            "constraints",
            "admissibility_basis"
        ]

        # Check for presence and non-emptiness
        for field in required_fields:
            value = queue_item.get(field)
            if value is None or (isinstance(value, (list, str)) and len(value) == 0):
                missing_fields.append(field)

        if missing_fields:
            # Distinguish between source missing (source grounding)
            # and admissibility_basis missing (admissibility field)
            if "source" in missing_fields:
                return ConstructionResult(
                    ok=False,
                    failure_type=MISSING_SOURCE_GROUNDING,
                    missing_fields=["source"],
                    detail="queue item is missing source grounding — cannot trace to event"
                )

            if "admissibility_basis" in missing_fields:
                return ConstructionResult(
                    ok=False,
                    failure_type=MISSING_ADMISSIBILITY_FIELD,
                    missing_fields=["admissibility_basis"],
                    detail="queue item is missing admissibility_basis — no authority explanation"
                )

            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_OPEN_ITEM,
                missing_fields=missing_fields,
                detail=f"queue item missing {len(missing_fields)} required fields for open status"
            )

        # Validate signal is canonical
        signal = queue_item.get("signal")
        if signal and signal not in self.CANONICAL_SIGNALS:
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_OPEN_ITEM,
                missing_fields=["signal"],
                detail=f"signal '{signal}' is not a canonical signal type"
            )

        # WQ-123 §3.3 / WQ-124 §6: open items must be constructable-authoritative
        # Non-authoritative influence-bearing state is eliminated (WQ-124)
        admissibility_class = queue_item.get("admissibility_class")
        if admissibility_class is not None:
            if admissibility_class not in CONSTRUCTABLE_CLASSES:
                return ConstructionResult(
                    ok=False,
                    failure_type=UNKNOWN_ADMISSIBILITY_CLASS,
                    missing_fields=["admissibility_class"],
                    detail=f"admissibility_class '{admissibility_class}' is not a constructable class"
                )
            if admissibility_class not in INFLUENCE_BEARING_CLASSES:
                return ConstructionResult(
                    ok=False,
                    failure_type=NON_AUTHORITATIVE_PROMOTION,
                    missing_fields=["admissibility_class"],
                    detail=(
                        f"open queue items must be constructable-authoritative; "
                        f"got '{admissibility_class}' — non-authoritative influence-bearing state is eliminated (WQ-124)"
                    )
                )

        return ConstructionResult(ok=True)


class DerivedArtifactConstructionGate:
    """
    Validates required fields from global_state_classification_schema.md §3.4 (WQ-123)
    before a derived artifact can be constructed.

    Required fields:
      - object_id (string)
      - created_at (ISO8601)
      - admissibility_class (one of CONSTRUCTABLE_CLASSES)
      - source_provenance.source_id (string)
      - source_provenance.authority_class ("canonical" | "derived" | "non-authoritative")
      - source_provenance.produced_at (ISO8601)
      - artifact_type (one of ARTIFACT_TYPES)
      - source_artifacts (non-empty list)
      - derivation_method (string)

    Additionally, if authority_class is "derived", provenance_chain must be non-empty.

    Returns a typed ConstructionResult. Never auto-fills missing fields.
    """

    # Valid artifact types from WQ-123 §3.4
    ARTIFACT_TYPES = {
        "handoff_packet",
        "summary",
        "wiki_entry",
        "computed_output",
    }

    # Valid authority classes for derived artifacts
    VALID_AUTHORITY_CLASSES = {"canonical", "derived", "non-authoritative"}

    def validate(self, artifact: Dict[str, Any]) -> ConstructionResult:
        """
        Validate a derived artifact dict for construction-time admissibility.

        Args:
            artifact: A dict that may represent a derived_artifact.

        Returns:
            ConstructionResult with ok=True if valid, or typed failure if not.
        """
        if not isinstance(artifact, dict):
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_DERIVED_ARTIFACT,
                missing_fields=["<artifact must be a dict>"],
                detail="artifact is not a dict"
            )

        missing_fields: List[str] = []

        # Check root-level required fields
        root_required = ["object_id", "created_at", "admissibility_class",
                         "artifact_type", "source_artifacts", "derivation_method"]
        for field in root_required:
            value = artifact.get(field)
            if value is None or (isinstance(value, (str, list)) and len(value) == 0):
                missing_fields.append(field)

        # Check source_provenance block
        provenance = artifact.get("source_provenance")
        if not provenance or not isinstance(provenance, dict):
            missing_fields.append("source_provenance")
        else:
            for field in ["source_id", "authority_class", "produced_at"]:
                if not provenance.get(field):
                    missing_fields.append(f"source_provenance.{field}")

        if missing_fields:
            # Distinguish source provenance absence specifically
            if "source_provenance" in missing_fields or any(
                f.startswith("source_provenance.") for f in missing_fields
            ):
                return ConstructionResult(
                    ok=False,
                    failure_type=MISSING_SOURCE_PROVENANCE,
                    missing_fields=missing_fields,
                    detail="derived artifact missing required source_provenance structure"
                )
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_DERIVED_ARTIFACT,
                missing_fields=missing_fields,
                detail=f"derived artifact missing {len(missing_fields)} required fields"
            )

        # Validate admissibility_class is enumerated (WQ-123 §2)
        admissibility_class = artifact.get("admissibility_class")
        if admissibility_class not in CONSTRUCTABLE_CLASSES:
            return ConstructionResult(
                ok=False,
                failure_type=UNKNOWN_ADMISSIBILITY_CLASS,
                missing_fields=["admissibility_class"],
                detail=f"admissibility_class '{admissibility_class}' is not a constructable class"
            )

        # Validate artifact_type
        artifact_type = artifact.get("artifact_type")
        if artifact_type not in self.ARTIFACT_TYPES:
            return ConstructionResult(
                ok=False,
                failure_type=UNCONSTRUCTABLE_DERIVED_ARTIFACT,
                missing_fields=["artifact_type"],
                detail=f"artifact_type '{artifact_type}' is not a valid derived artifact type"
            )

        # Validate authority_class value
        authority_class = (provenance or {}).get("authority_class")
        if authority_class not in self.VALID_AUTHORITY_CLASSES:
            return ConstructionResult(
                ok=False,
                failure_type=MISSING_AUTHORITY_CLASS,
                missing_fields=["source_provenance.authority_class"],
                detail=f"authority_class '{authority_class}' is not a valid class"
            )

        # If authority_class is "derived", provenance_chain must be non-empty (WQ-123 §3.4)
        if authority_class == "derived":
            chain = (provenance or {}).get("provenance_chain")
            if not chain or (isinstance(chain, list) and len(chain) == 0):
                return ConstructionResult(
                    ok=False,
                    failure_type=BROKEN_PROVENANCE_CHAIN,
                    missing_fields=["source_provenance.provenance_chain"],
                    detail=(
                        "derived artifact with authority_class='derived' must carry "
                        "a non-empty provenance_chain"
                    )
                )

        return ConstructionResult(ok=True)
