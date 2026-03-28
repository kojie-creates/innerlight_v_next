# Work Queue

## Open

---

### 2026-03-27 — Externalize profile candidate data from runtime_entrypoint_wired.py

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (already_satisfied — end state confirmed present in current source-of-truth files without requiring implementation; `_CANDIDATE_DATA_DIR` declared at line 37 of `runtime_entrypoint_wired.py` pointing to `runtime/data/profile_candidates/`; `_get_profile_candidate_source()` reads data-driven JSON files; no hardcoded inline payloads present; candidate files `chelsea-schoonover.json` and `jake-mcdonough.json` confirmed present with full payloads; all success criteria satisfied; no Engineering, QA, or RTK chain triggered)

---

### 2026-03-27 — Clarify packaging_readiness conditional state

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared — derivation path traced from `_runtime_health_defaults()` boot default through `_update_runtime_health_state()` host probe evaluation gate; `conditional` confirmed as correct canonical idle truth for any session where no `/client` command has run and `_probe_client_capabilities()` has not fired; `ready` is only set when `host_probe_results` contains truthy `file_creation` + `pdf_rendering` + `package_creation`; all three success criteria satisfied: derivation path traced, valid states defined, reporting confirmed truthful; canonical state definition written to `canonical/schemas/packaging_readiness_states.md` covering both valid states, full derivation path, operator guidance table, and constraints; no code changes required — reporting was already correct; operator ambiguity removed via documentation)

---

### 2026-03-27 — Close manifest and runpack truth gap

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared — full reconciliation run against all 35 manifest-declared files; all confirmed present in runpack; one undeclared required file found: `runtime/memory/memory_store.py` — imported by both `host_router.py` and `runtime_entrypoint_wired.py`, added during memory layer implementation but never declared in manifest; `gpt_runpack_v1.md` updated to declare `runtime/memory/memory_store.py`; intentional bootstrap duplicate (`innerlight_bootstrap.py` at runpack root = MCP working entry point; `runtime/entry/innerlight_bootstrap.py` = in-package copy) documented explicitly in manifest packaging rules; `__init__.py` policy documented — structural files not individually enumerated, covered by packaging rule; truth gap report written to `distributions/manifests/gpt_runpack_v1_truth_gap_report.md`; manifest is now authoritative)

---

### 2026-03-27 — Rebuild GPT runpack from current manifest

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (already_satisfied — live directory inspection confirmed all three previously-flagged missing directories are present and fully populated: `runtime/identity/` contains `identity_loader.py` + `__init__.py`; `runtime/providers/` contains `registry.py` + `policy.py` + `__init__.py`; `runtime/signal/` contains `signal_engine.py` + `__init__.py`; all existing runpack contents intact; manifest and runpack confirmed in sync as part of ticket 2 reconciliation; no rebuild required; distribution-packager handoff not triggered)

---

### 2026-03-27 — Introduce RuntimeStateUpdate parameter object in host_router.py

status: open

goal:
Replace repeated runtime identity kwargs in `host_router.py` with a structured parameter object to reduce signature sprawl and improve maintainability.

success_criteria:

- repeated runtime identity fields are carried through a single structured object or equivalent
- `_finalize_route_state` and `_update_runtime_health_state` no longer require long repeated runtime identity kwarg lists
- behavior remains unchanged
- adding a new runtime identity field becomes a single-location update

constraints:

- do not alter runtime truth rules
- do not change output contracts
- keep the refactor behavior-preserving and scoped to parameter handling

---

### 2026-03-27 — Define host capability contract

status: open

goal:
Make host capabilities explicit and inspectable so host behavior is governed by a declared contract rather than inferred assumptions.

success_criteria:

- host capabilities are defined canonically
- the contract includes at least visible path support, attachment handoff support, download support, writable staging, and delivery confirmation
- runtime reporting can reference the declared capability contract
- host-specific behavior becomes easier to reason about and verify

constraints:

- do not collapse shared-runtime truth into host-specific assumptions
- do not redesign the full host layer while defining the contract
- preserve the existing strict shared-runtime versus host-layer boundary

---

### 2026-03-27 — Add artifact lifecycle model

status: open

goal:
Formalize artifact state transitions so delivery truth is represented as a lifecycle rather than a binary exists-or-not condition.

success_criteria:

- artifact lifecycle states are defined canonically
- the lifecycle covers at least staged, rendered, packaged, handed_off, and user_visible
- `/client` truth and handoff reporting can map to lifecycle state
- delivery status becomes more precise than simple bundle existence

constraints:

- do not fake lifecycle advancement without real evidence
- do not weaken current handoff truth rules
- preserve the requirement that user-visible handoff must be confirmed before executed promotion

---

### 2026-03-27 — Unify runtime and debug state terminology

status: open

goal:
Normalize overlapping field names and meanings across `/runtime`, `/debug`, kernel snapshot, and handoff-related state surfaces.

success_criteria:

- identical concepts use identical names across runtime surfaces
- divergent terms for the same concept are identified and resolved
- `/runtime` and `/debug` become easier to compare directly
- operator-facing terminology drift is reduced

constraints:

- do not rename fields casually without checking schema and downstream impact
- do not introduce new concepts where only naming cleanup is needed
- preserve locked output contracts unless an intentional contract update is approved

---

### 2026-03-27 — Formalize memory tier definitions

status: open

goal:
Define memory tiers clearly so runtime memory, normalized kernel memory, and persistent or profile memory are distinguished without ambiguity.

success_criteria:

- memory tiers are defined canonically
- each tier has a clear purpose and visibility boundary
- operator-facing commands expose only the intended memory surfaces
- memory behavior is easier to reason about across runtime and host layers

constraints:

- do not expand memory scope just because it can be named
- do not expose internal state beyond current bounded visibility rules
- preserve the distinction between state truth and human-visible reporting

---

### 2026-03-27 — Add lightweight MCP-facing health endpoint

status: open

goal:
Provide a simple external health check so tooling can verify service availability without requiring a full runtime command call.

success_criteria:

- a lightweight endpoint exists for service availability checking
- the endpoint can distinguish server-up truth from command execution truth
- external tools can use the endpoint to detect bridge availability quickly
- the endpoint is minimal and does not expose sensitive internal state

constraints:

- do not turn the endpoint into a duplicate runtime surface
- do not expose hidden internal details
- keep the endpoint strictly scoped to availability and minimal diagnostics

---

### 2026-03-27 — Build bounded trace and replay validation surface

status: open

goal:
Create a bounded structural replay surface for the last decisive execution path using current runtime packets and router events.

success_criteria:

- the system can reconstruct the last decisive execution path structurally
- replay uses bounded runtime artifacts such as router events, delta packets, and handoff packets
- the surface does not expose hidden chain-of-thought or sensitive internal dumps
- operators can inspect recent execution flow more clearly

constraints:

- do not expose private reasoning
- do not convert replay into a full raw event dump
- keep the surface bounded, structural, and aligned with current visibility rules

---

### 2026-03-27 — Add memory retrieval layer and /memory command

**source:** system_design
**signal:** implementation
**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — Architect recommended separate memory block injection in \_handle_general_conversation() after identity block, cap at 20 most recent events for /memory; Engineering added read_all() to memory_store.py, registered /memory in command_registry.md and innerlight_schemas.md, implemented \_render_memory() in runtime_entrypoint_wired.py wired into command_model_executor() and EXECUTED_COMMANDS, imported \_mem_read_all in both runtime_entrypoint_wired.py and host_router.py, injected [INNERLIGHT MEMORY CONTEXT] block in \_handle_general_conversation() after identity block additive only; QA PASS on all six checks; RTK truth_cleared_final_report; sync to MacBook required to activate)

---

### 2026-03-27 — Persist memory_store across subprocess boundaries

**source:** system_observation
**signal:** implementation
**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — root cause identified: MCP server spawns a fresh subprocess per command, in-memory \_store evaporates between calls; MCP ingress wiring was already correct; Engineering added json/os/Path imports, \_STORE_FILE path derived from INNERLIGHT_ROOT env var or file-relative fallback, \_load_store() at module init with malformed-line skip and exception safety, append() write-through to .jsonl with auto mkdir and non-fatal exception handling; host_router.py and runtime_entrypoint_wired.py untouched; QA PASS on all five checks; RTK truth_cleared_final_report; sync to MacBook required before verification via /runtime memory_events_recorded field)

---

### 2026-03-27 — Wire memory activation into the runtime

**source:** system_design
**signal:** implementation
**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — Architect identified \_finalize_route_state() as correct activation point and produced bounded Engineering recommendation; Engineering added \_maybe_record_memory_event() to host_router.py with selection rule enforcement, first-of-type guard via \_mem_count(), and schema-compliant event construction; \_mem_create_event/\_mem_append/\_mem_count imported from memory_store; call wired at end of \_finalize_route_state(); \_render_runtime() gains memory_events_recorded field via \_mem_count() import in runtime_entrypoint_wired.py; QA PASS on all five checks; RTK truth_cleared_final_report; no command routing or schema files modified; /verify passes unchanged)

---

### 2026-03-27 — Work Item — Introduce Memory Layer (memory_event)

**source:** system_design
**signal:** structural_design
**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (already_satisfied — all four success criteria confirmed present: memory_event_schema.md exists at canonical/schemas/ with locked 5W1H field authority and explicit selection rule; field semantics documented and non-overlapping; runtime/memory/memory_store.py implements create_event() and append() with full schema validation; memory layer explicitly distinguished from signals, experiments, and handoff packets in both schema doc and store docstring; no implementation triggered)

---

### 2026-03-27 — Load and inject canonical identity context into conversation turns

status: done
closed_at: 2026-03-27
closed_by: Product Steward (truth_cleared_final_report — Engineering implemented identity_loader.py and __init__.py in runtime/identity/; HostRouter.__init__() loads all three canonical/identity/ files at startup and stores result in self._identity_context; _handle_general_conversation() prepends [INNERLIGHT IDENTITY CONTEXT] block to every general turn; /runtime reports identity_context_loaded: true|false; _handle_system_query() and _handle_command_followup() untouched; QA PASS; RTK truth_cleared_final_report; no packaging required)

---

### 2026-03-27 — Lock Core Identity and Behavioral Foundation

status: done
closed_at: 2026-03-27
closed_by: Product Steward (Architect produced all three files at canonical/identity/: SOUL.md defines signal-first principle, talking stick rule, Truth Edge + Meaning Surface, and ORIN-BLADE pairing; IDENTITY.md defines Orin Blade name and identity expression; USER.md defines tone, constraint, and interaction style; no concept duplication across files; no conflicts; all three minimal and non-redundant; identity loader implementation confirmed active at runtime via downstream implementation ticket)

---

### 2026-03-26 — Ingest Claude Handoff Spec into System

status: done
closed_at: 2026-03-26
closed_by: Product Steward (ingestion already satisfied — SYSTEM_LAYERS.md formally declares InnerLight_Claude_Handoff.md at canonical path innerlight_v_next/InnerLight_Claude_Handoff.md with authority scope "source-of-truth for all implementation decisions")

---

### 2026-03-26 — Implement Signal Runtime Engine

status: done
closed_at: 2026-03-26
closed_by: Product Steward (end state already satisfied — runtime/signal/signal_engine.py implements the full Read → Clarify → Self-evaluate → Collapse → Archetype mapping → Response pipeline; closed via handoff_out_on_already_satisfied)

---

### 2026-03-26 — Implement Home and Chat Surfaces

status: done
closed_at: 2026-03-27
closed_by: Product Steward (end state already satisfied — closed via handoff_out_on_already_satisfied)

---

### 2026-03-26 — Implement Agent Reveal and Management System

status: done
closed_at: 2026-03-27
closed_by: Product Steward (end state already satisfied — closed via handoff_out_on_already_satisfied)

---

### 2026-03-26 — Implement Sessions Timeline

status: done
closed_at: 2026-03-27
closed_by: Product Steward (end state already satisfied — closed via handoff_out_on_already_satisfied)

---

### 2026-03-26 — Implement Persistence Layer

status: done
closed_at: 2026-03-27
closed_by: Product Steward (end state already satisfied — closed via handoff_out_on_already_satisfied)

---

## Phase 5 — Provider registry and selection policy (all done)

- Phase 5a: Provider registry — done 2026-03-26
- Phase 5b: Selection policy — done 2026-03-26
- Phase 5c: model_host becomes derived — done 2026-03-26
- Phase 5d: classification precedence fix — done 2026-03-26

## Phase 4 — Behavior design inside the boundary (all done)

- Phase 4a: ingress surface field — done 2026-03-26
- Phase 4b: system_query response policy — done 2026-03-26
- Phase 4c: command_followup context preservation — done 2026-03-26

## Phase 3 — What InnerLight does with control (all done 2026-03-26)

- Phase 3a: Host adapter identity enforcement
- Phase 3b: Minimal decision policy in conversation mediation
- Phase 3c: Minimal intent signal in mediation output — not_needed

---

### 2026-03-26 — Tighten slash-command argument validation at ingress

status: done
closed_at: 2026-03-26
closed_by: Product Steward (implementation complete — _ARGS_PERMITTED = {/profile, /client, /advice}; all other valid commands reject non-empty args_text; /verify SYSTEM VERIFIED unchanged)

---

### 2026-03-25 — Deploy Phase 1 ingress ownership (FastAPI runtime boundary)

status: done
closed_at: 2026-03-26
closed_by: Product Steward (implementation complete — FastAPI ingress server written to server/main.py; /verify SYSTEM VERIFIED with new nonce)

---

### 2026-03-25 — Add execution proof lane to /verify

status: done
closed_at: 2026-03-25
closed_by: Product Steward (truth_cleared_final_report — execution_proof.py implemented; nonce-write-hash-readback cycle confirmed; QA PASS; RTK truth_cleared_final_report)

---

### 2026-03-24 — Align runpack shape with internal package structure contract

status: done
closed_at: 2026-03-27
closed_by: Product Steward (end state already satisfied — v1_gpt_runpack contains proper nested Python package tree; closed via handoff_out_on_already_satisfied)

---

### 2026-03-24 — Enable true runtime boundary execution within GPT environment

status: done
closed_at: 2026-03-27
closed_by: Product Steward (chain executed to truth_cleared_final_report — GPT EXECUTION PROOF block added to gpt_runtime_append.py; live bootstrap execution confirmed execution_state: confirmed with real nonce and timestamp)

---

### 2026-03-24 — Enforce slash-command ingress through GPT host wrapper

status: done
closed_at: 2026-03-24
closed_by: Product Steward (already_satisfied — process_user_turn() enforces slash-first routing)

---

### 2026-03-24 — Validate packet construction against lifecycle authority

status: done
closed_at: 2026-03-24
closed_by: Product Steward (qa-tester compliance report produced — verdict: FAIL; two blocking findings identified; no fixes implemented; stop_condition met)

---

### 2026-03-24 — Investigate QA handoff suppression in implementation flow

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared_final_report — root cause: initial packet construction sets handoff_to: none based on stop_condition misapplication)
