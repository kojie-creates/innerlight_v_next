"""
InnerLight Signal Runtime Engine

Implements the signal processing pipeline defined in:
  InnerLight_Claude_Handoff.md — Sections 3–9

Pipeline steps (applied in order before model generation):
  1. Read       — identify candidate signals from input
  2. Clarify    — if dominant signal unclear, return clarification needed
  3. Self-evaluate — apply Movement / Persistence / Irreducibility tests
  4. Collapse   — select one dominant signal; discard all others
  5. Archetype mapping — map dominant signal to canonical archetype
  6. Response construction — determine response type (clarify / reflect / resolve)

Scope boundary:
  - Governs non-command conversational input only.
  - Does not expose signal logic, archetype labels, or runtime mechanics to the user.
  - Does not blend signals or produce multi-branch responses.
  - Produces a SignalContext consumed upstream before model generation.
  - Does not call the model; does not generate response text.

Signal categories (canonical):
  decision | boundary | creation | care | insight

Archetype mapping (fixed, never changes):
  decision  → Sovereign
  boundary  → Protector
  creation  → Weaver
  care      → Steward
  insight   → Mystic

Response types (limited to):
  clarify | reflect | resolve
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# ---------------------------------------------------------------------------
# Constants — canonical, must not change
# ---------------------------------------------------------------------------

SIGNAL_CATEGORIES: frozenset[str] = frozenset(
    {"decision", "boundary", "creation", "care", "insight"}
)

# Archetype map: signal category → archetype name
# Fixed per spec. Never duplicated, never extended at runtime.
_ARCHETYPE_MAP: dict[str, str] = {
    "decision": "Sovereign",
    "boundary": "Protector",
    "creation": "Weaver",
    "care": "Steward",
    "insight": "Mystic",
}

# Token sets per signal category — pattern-based, OS-vocabulary-anchored.
# These are heuristic indicators only; signal selection is not NLP inference.
# Weak matches produce low confidence; self-evaluation gates dominance.
_SIGNAL_TOKENS: dict[str, frozenset[str]] = {
    "decision": frozenset({
        "decide", "decision", "choose", "choice", "option", "should i",
        "which path", "direction", "commit", "pick", "go with", "move forward",
        "not sure what", "unsure", "stuck on", "confused about what",
        "which one", "or stay", "or leave",
    }),
    "boundary": frozenset({
        "boundary", "limit", "stop this", "enough", "protect", "my space",
        "overwhelmed", "too much", "drained", "pushed", "pressured",
        "can't keep", "say no", "stand up", "holding it all", "exhausted by",
        "depleted", "overextended",
    }),
    "creation": frozenset({
        "create", "build", "design", "launch", "write", "start a",
        "project", "idea", "vision", "product", "new thing", "bring to life",
        "ship", "develop", "craft", "initiate", "start building",
        "want to make",
    }),
    "care": frozenset({
        "care for", "caring for", "support someone", "relationship", "feeling hurt",
        "someone i love", "someone i care", "connection", "grief", "loss",
        "healing", "tender", "worried about someone", "holding space",
        "someone is struggling", "someone close", "loved one",
    }),
    "insight": frozenset({
        "understand", "meaning", "pattern", "realize", "see clearly",
        "what is this", "why do i", "questioning", "truth about",
        "deeper", "root of", "perspective", "reflection on",
        "thinking about why", "what does it mean", "trying to see",
    }),
}

# Dominance confidence threshold — a signal must score at or above this
# value across all three self-evaluation tests to be considered dominant.
_DOMINANCE_THRESHOLD: float = 0.5

# Single-signal certainty threshold — if the top candidate exceeds this
# margin over the second candidate, clarification is skipped.
_CLARITY_MARGIN: float = 0.15


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class SignalCandidate:
    """
    A candidate signal identified during the Read step.

    Scores are normalised 0.0–1.0. All three self-evaluation tests must
    be passed (score >= threshold) for a candidate to become dominant.
    """

    category: str

    # Raw token match score — basis for self-evaluation seeding.
    raw_score: float = 0.0

    # Self-evaluation test scores (Section 5 of spec).
    movement_score: float = 0.0       # Does the signal create direction?
    persistence_score: float = 0.0    # Does it remain after clarification?
    irreducibility_score: float = 0.0 # Can it be reduced further?

    @property
    def evaluation_score(self) -> float:
        """
        Composite score across all three self-evaluation tests.
        All three tests are weighted equally per spec.
        """
        return (
            self.movement_score
            + self.persistence_score
            + self.irreducibility_score
        ) / 3.0

    @property
    def passes_self_evaluation(self) -> bool:
        """
        A signal passes only if all three tests individually meet threshold.
        A high composite score does not compensate for a failing individual test.
        """
        return (
            self.movement_score >= _DOMINANCE_THRESHOLD
            and self.persistence_score >= _DOMINANCE_THRESHOLD
            and self.irreducibility_score >= _DOMINANCE_THRESHOLD
        )


@dataclass
class SignalContext:
    """
    Output of the full signal pipeline.

    Consumed upstream before model generation.
    Must not be exposed to the user or included in response text.

    Fields:
        dominant_signal   — the single active signal category, or "" if
                            clarification is required before proceeding.
        archetype         — the mapped archetype, or "" if not yet resolved.
        response_type     — one of: clarify | reflect | resolve
        clarification_needed — True when dominant signal is not yet clear;
                            the response must be a single clarifying question.
        pipeline_applied  — sentinel confirming the pipeline ran.
    """

    dominant_signal: str = ""
    archetype: str = ""
    response_type: str = "clarify"
    clarification_needed: bool = True
    pipeline_applied: bool = True

    # Internal diagnostics — never forwarded to response layer or UI.
    _candidates: list[SignalCandidate] = field(default_factory=list, repr=False)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------


class SignalEngine:
    """
    InnerLight Signal Processing Pipeline.

    Applies the full Read → Clarify → Self-evaluate → Collapse →
    Archetype mapping → Response construction sequence.

    Each step is bounded and explicit.
    No step may be skipped.
    No downstream step may occur before dominant signal selection.
    """

    def process(
        self,
        raw_input: str,
        *,
        prior_signal: Optional[str] = None,
    ) -> SignalContext:
        """
        Execute the full signal pipeline and return a SignalContext.

        Does not call the model, generate response text, or modify any
        external state.  Downstream code is responsible for forwarding
        the SignalContext to the response layer.

        Args:
            raw_input:     The raw user message (non-command input only).
            prior_signal:  If a clarification question was asked in the
                           previous turn, the signal category that prompted
                           it.  Used to boost persistence scoring.

        Returns:
            SignalContext — ready for injection before model generation.
        """
        ctx = SignalContext()

        # Step 1 — Read
        candidates = self._read_signal(raw_input, prior_signal=prior_signal)
        ctx._candidates = candidates

        # Step 2 — Clarify (check if any candidate is viable at all)
        if not candidates:
            ctx.clarification_needed = True
            ctx.response_type = "clarify"
            return ctx

        # Step 3 — Self-evaluate
        candidates = self._self_evaluate(candidates, raw_input)

        # Step 4 — Collapse
        dominant, clarification_needed = self._collapse(candidates)

        if clarification_needed or dominant is None:
            ctx.clarification_needed = True
            ctx.response_type = "clarify"
            ctx._candidates = candidates
            return ctx

        # Step 5 — Archetype mapping
        archetype = _ARCHETYPE_MAP[dominant.category]

        # Step 6 — Response construction
        response_type = self._determine_response_type(
            dominant, prior_signal=prior_signal
        )

        ctx.dominant_signal = dominant.category
        ctx.archetype = archetype
        ctx.response_type = response_type
        ctx.clarification_needed = False
        ctx._candidates = candidates

        return ctx

    # ------------------------------------------------------------------
    # Step 1: Read Signal
    # ------------------------------------------------------------------

    def _read_signal(
        self,
        raw_input: str,
        *,
        prior_signal: Optional[str] = None,
    ) -> list[SignalCandidate]:
        """
        Identify candidate signals present in the input.

        Uses token pattern matching against OS-vocabulary anchors.
        Does not use NLP inference or model calls.

        Rules:
          - Only candidates with a non-zero raw score are included.
          - prior_signal (from a clarification turn) receives a persistence boost.
          - Candidates are sorted by raw_score descending for evaluation.
        """
        normalised = raw_input.lower()
        candidates: list[SignalCandidate] = []

        for category, tokens in _SIGNAL_TOKENS.items():
            matches = sum(1 for t in tokens if t in normalised)
            if matches == 0:
                continue

            # Normalise against token set size — partial match is intentional.
            raw_score = min(matches / max(len(tokens) * 0.2, 1.0), 1.0)

            # Persistence boost when this signal was already flagged in prior turn.
            if prior_signal == category:
                raw_score = min(raw_score + 0.3, 1.0)

            candidates.append(
                SignalCandidate(category=category, raw_score=raw_score)
            )

        candidates.sort(key=lambda c: c.raw_score, reverse=True)
        return candidates

    # ------------------------------------------------------------------
    # Step 3: Self-evaluate
    # ------------------------------------------------------------------

    def _self_evaluate(
        self,
        candidates: list[SignalCandidate],
        raw_input: str,
    ) -> list[SignalCandidate]:
        """
        Apply the three self-evaluation tests to each candidate.

        Tests (Section 5 of spec):
          Movement       — Does this signal create direction or consequence?
          Persistence    — Does it remain after clarification?
          Irreducibility — Can it be reduced further? If yes, not dominant.

        Scoring is derived from raw_score and relative candidate standing.
        Each test score is 0.0–1.0. All three must meet threshold individually.
        """
        if not candidates:
            return candidates

        top_score = candidates[0].raw_score
        total_candidates = len(candidates)

        # Compute the gap between the top candidate and second for irreducibility.
        # A wider gap means the top signal is more irreducible.
        # All candidates below the top are considered reducible if the top is clear.
        second_score = candidates[1].raw_score if total_candidates > 1 else 0.0
        top_gap = top_score - second_score  # gap from top to runner-up

        for idx, candidate in enumerate(candidates):
            rel = candidate.raw_score / top_score if top_score > 0 else 0.0

            # Movement: the top-ranked candidate has strongest direction.
            # Scores decay for lower-ranked candidates.
            candidate.movement_score = round(rel * 0.9, 3)

            # Persistence: boosted when candidate is the only strong match,
            # or when prior_signal matches (handled in Read already via raw boost).
            candidate.persistence_score = round(
                rel * (1.0 if total_candidates == 1 else 0.8), 3
            )

            # Irreducibility: the top candidate is irreducible when it clearly
            # dominates (large gap to runner-up). Lower-ranked candidates are
            # reducible when the top candidate is clear.
            if total_candidates == 1:
                # Only one candidate — fully irreducible.
                irreducibility = 1.0
            elif idx == 0:
                # Top candidate: irreducibility scales with gap to second.
                # At gap=0 → 0.35 (below threshold); at gap=top_score → 1.0.
                irreducibility = 0.35 + 0.65 * (top_gap / max(top_score, 0.01))
            else:
                # Non-top candidates: reducible — this signal is not dominant.
                irreducibility = max(0.35 - 0.1 * idx, 0.0)

            candidate.irreducibility_score = round(min(irreducibility, 1.0), 3)

        return candidates

    # ------------------------------------------------------------------
    # Step 4: Collapse
    # ------------------------------------------------------------------

    def _collapse(
        self,
        candidates: list[SignalCandidate],
    ) -> tuple[Optional[SignalCandidate], bool]:
        """
        Collapse to exactly one dominant signal.

        Rules:
          - Only candidates that pass all three self-evaluation tests qualify.
          - If exactly one qualifying candidate exists, it is dominant.
          - If multiple qualifying candidates exist, the top scorer is dominant
            only when its evaluation_score exceeds the second by _CLARITY_MARGIN.
          - If no candidate qualifies, or the margin is insufficient,
            clarification is required.

        Returns:
            (dominant_candidate, clarification_needed)
        """
        qualifying = [c for c in candidates if c.passes_self_evaluation]

        if not qualifying:
            return None, True

        if len(qualifying) == 1:
            return qualifying[0], False

        # Multiple qualifying candidates — check clarity margin.
        qualifying.sort(key=lambda c: c.evaluation_score, reverse=True)
        top = qualifying[0]
        second = qualifying[1]

        margin = top.evaluation_score - second.evaluation_score
        if margin >= _CLARITY_MARGIN:
            return top, False

        # Margin insufficient — clarification required.
        return None, True

    # ------------------------------------------------------------------
    # Step 6: Response construction
    # ------------------------------------------------------------------

    def _determine_response_type(
        self,
        dominant: SignalCandidate,
        *,
        prior_signal: Optional[str] = None,
    ) -> str:
        """
        Determine the appropriate response type for the dominant signal.

        Response types (spec Section 9):
          clarify  — ask one question (only when signal not yet clear)
          reflect  — short restatement of the signal
          resolve  — clear directional response

        Rules:
          - If this is the first clear read of the signal (no prior context),
            prefer reflect — restate before resolving.
          - If prior_signal matches and signal has persisted, resolve.
          - Clarify is only returned from the collapse step, not here.
        """
        if prior_signal is not None and prior_signal == dominant.category:
            # Signal persisted through clarification — resolve.
            return "resolve"

        if dominant.evaluation_score >= 0.75:
            # High confidence on first read — resolve directly.
            return "resolve"

        # Default: reflect first.
        return "reflect"
