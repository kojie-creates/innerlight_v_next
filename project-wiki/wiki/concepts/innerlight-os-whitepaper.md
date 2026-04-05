---
authority: derived
source: raw/pdf--InnerLight_OS_Final_Full_With_Boundary_v2.md
last_updated: 2026-04-05
---

# InnerLight OS Whitepaper

InnerLight OS is a **verification-constrained execution runtime** designed to enforce structural constraints on what is allowed to become real within AI systems. It solves the critical problem that modern AI systems generate outputs without requiring verification against reality — allowing invalid states to influence future behavior.

## Core Invariant

The foundational constraint is absolute:

> **Only states that are admissible at time t are allowed to become real.**

This is not a guideline or best practice. It is a constraint on existence within the system. A state that fails admissibility is not merely rejected — it is prevented from executing, influencing, and persisting. System failure occurs when this invariant is violated.

## System Definition

InnerLight OS treats outputs not as answers but as **claims**. A claim has no authority to act until it passes through an **execution boundary** that determines admissibility. Only after this evaluation may it become real.

**Agents produce work. The runtime decides whether that work is allowed to exist.**

## Key Concepts

### Execution Boundary

The execution boundary is the single point where the system decides whether a candidate state is allowed to become real. It evaluates:

- Whether the state was produced through a valid causal chain
- Whether it conflicts with the current canonical state
- Whether the authority that produced it is valid at this moment
- Whether required artifacts are present and verified

If any check fails, the candidate disappears entirely — no partial acceptance.

**Critical property:** Enforcement is implemented as the only path. No agent, role, or system component can bypass the boundary. All state mutation occurs within it. If an alternative route exists outside the boundary, the system is not enforcing its invariant.

### Admissibility

Admissibility is the determination of whether a state is allowed to exist and execute within the system. It is evaluated at the **moment of commitment**, not at the moment of proposal. A state may have been valid when proposed but become invalid if conditions change (authority revocation, canonical state evolution).

The system resolves this by evaluating all candidates against reality at time t — **time consistency**.

### Non-Participation

A rejected state is not stored as a failed attempt. It is treated as if it never existed:

- Does not enter memory
- Does not bias routing
- Does not influence scoring
- Does not alter future admissibility decisions

This property prevents systems from accumulating hidden errors over time.

### Mutation

The system is only allowed to change at one point: **after admissibility has been confirmed**.

- Before confirmation: all states are hypothetical
- After confirmation: states are real and canonical
- Mutation is atomic — either the entire state transition occurs, or none of it does
- No partial mutation or intermediate states can leak into the system

All state mutation occurs exclusively within the execution boundary.

### Enforcement

Enforcement is not implemented as a check that runs — it is implemented as the only path. The key properties:

- No alternative route from candidate state to execution exists
- All state mutation occurs within the boundary
- All execution is triggered from within the boundary
- If any path exists outside it, the system is no longer enforcing its invariant

### Time Consistency

Admissibility must be evaluated at the moment of commitment because:

- Authority may be revoked between proposal and commitment
- The canonical state may evolve
- Conditions may change

The system resolves this by evaluating all candidates against reality at time t.

## System Boundary

InnerLight OS defines its authority boundary precisely:

**Inside the system:** Reality is governed by admissibility
- Full control over what states are allowed to exist
- Full control over what transitions are permitted
- Full control over what influence is carried forward
- Complete enforcement of the admissibility constraint

**Outside the system:** Reality is governed by how committed outputs are used
- The system has no control after commitment
- Entities outside the system do not participate in admissibility
- The system does not claim to govern external consequences

This distinction is critical. Once a state has been admitted and becomes canonical, it may be used, observed, or acted upon outside the system. InnerLight OS guarantees only that the state was valid at the moment it became real — not that external interpretations or applications are correct.

## State Flow and Transitions

### Flow of Execution

1. **Signal:** Input enters the system treated as signal — an observation of intent, not a declaration of truth
2. **Candidate State:** The system constructs a proposed version of reality (may contain assumptions, incomplete reasoning, invalid conclusions)
3. **Dual Reality:** Two realities exist simultaneously:
   - Canonical state — what is known to be true
   - Candidate state — what is proposed as true
4. **Execution Boundary:** The candidate is evaluated for admissibility
5. **Committed State:** If admissible, the candidate becomes canonical; if rejected, it disappears

### Allowed State Transitions

- signal → candidate
- candidate → verification_pending
- verification_pending → committed (if admissible)
- verification_pending → rejected (if inadmissible)
- committed → canonical

### Forbidden Transitions

- signal → canonical
- candidate → canonical
- rejected → canonical
- rejected → candidate

Rejected states create zero residue in the system.

## Verification Schema

Verification requires simultaneous passage of all checks:

- Authority validity (role is authorized at time t)
- Artifact presence (all required artifacts exist)
- Criteria satisfaction (state meets all validation rules)
- Canonical consistency (no conflicts with current state)
- Mutation legality (transition is valid according to state model)
- Freshness at time t (admissibility evaluated at commitment time)

All checks must pass simultaneously. If any fails, the entire candidate is rejected.

## Failure Conditions

The system is considered broken if any of the following occur:

- A state mutates outside the boundary
- Execution occurs without admissibility evaluation
- Rejected states influence future outcomes
- Authority is assumed rather than enforced
- The boundary is bypassable

## Cross-References

- **[Schemas](concepts/schemas.md)** — Detailed schema definitions for verification, mutation, and state transitions
- **[Governance Overview](concepts/governance-overview.md)** — Work queue routing, signal classification, and role chain execution
- **[Router — Command Router](concepts/router.md)** — Host-side routing layer implementing execution boundary enforcement

The execution boundary and admissibility model are the operational core of InnerLight's governance and routing systems.

## Memory Model

- Only committed states persist in canonical memory
- Rejected states never enter any memory tier
- Rejected states produce no mutation, no dispatch, and no persistence
- The system remains fully auditable through immutable execution traces

## Observability and Testing

- System must reject 100% of inadmissible states
- Each turn produces an immutable trace including state, checks, result, and timestamps
- The system must remain fully auditable
