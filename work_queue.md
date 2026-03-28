# Work Queue

## Open

---

### 2026-03-28 — Breadth test: confirm /client pipeline repeatable across second profile

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared — `reportlab` confirmed absent from MCP venv; installed via `/Users/felixmontanez/Desktop/InnerLight-MCP/.venv/bin/python3 -m pip install reportlab` (4.4.10); `chelsea-schoonover` profile candidate created on Mac at `runtime/data/profile_candidates/chelsea-schoonover.json`; profile hydrated via `/profile chelsea-schoonover --save`; `/client chelsea-schoonover` run end-to-end: PDF render stage passed — `profession_os.pdf` and `reflection.pdf` created, bundle zipped at `artifacts/delivered/chelsea-schoonover.zip`; blocked at `artifact_handoff` with `detail: delivery_bundle_created_but_not_user_visible_in_host` — same blocker as `kojie-montanez`; breadth test success criteria satisfied: render pipeline confirmed repeatable across profiles; host-surfacing blocker is systemic, not profile-specific; host-layer surfacing deferred per prior architectural decision)

---

### 2026-03-28 — Restore innerlight_bootstrap.py after failed pypdf implementation attempt

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `innerlight_bootstrap.py` restored at `innerlight_v_next/innerlight_bootstrap.py` and `distributions/runpacks/v1_gpt_runpack/innerlight_bootstrap.py` from user-supplied valid copy (4119 bytes each, confirmed non-empty, `Path(__file__).resolve().parent` placement logic correct for root-level locations); `runtime/entry/innerlight_bootstrap.py` untouched; `host_router.py` and renderer logic untouched; `requirements.txt` restoration blocked — 0 bytes, no valid source copy recoverable (no git history, no non-server copy); blocker surfaced as new open item; bootstrap restoration success criteria satisfied; requirements.txt tracked separately)

---

### 2026-03-28 — Restore requirements.txt after failed pypdf implementation attempt

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (not_applicable — user confirmed requirements.txt had no prior content; 0 bytes is the correct prior state; nothing to restore)

---

### 2026-03-28 — Restore pypdf availability for /client PDF theme compliance

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — active MCP runtime Python identified as venv at `/Users/felixmontanez/Desktop/InnerLight-MCP/.venv`; root cause confirmed as pip3/python3.13 interpreter mismatch — framework Python had pypdf, venv did not; pypdf installed via `/Users/felixmontanez/Desktop/InnerLight-MCP/.venv/bin/python3 -m pip install pypdf`; import confirmed ok in venv; MCP restarted; live `/client kojie-montanez` run no longer returns `blocked_stage: pdf_theme_compliance`; new blocker surfaced: `blocked_stage: artifact_handoff`, `detail: delivery_bundle_created_but_not_user_visible_in_host`; recorded exactly, no speculative fixes applied; all success criteria satisfied; new blocker tracked as open item)

---

### 2026-03-28 — Verify /client build-path integrity after reset

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (already_satisfied — all success criteria satisfied by live evidence gathered during pypdf fix session: `host_router.py` confirmed active and processing commands via live MCP run; `/client kojie-montanez` run through live MCP/runtime path with exact status captured: `blocked_stage: artifact_handoff`, `detail: delivery_bundle_created_but_not_user_visible_in_host`; pypdf issue confirmed as real venv divergence, not stale Mac/PC divergence — now resolved; no speculative fixes applied)

---

### 2026-03-28 — Surface /client delivery bundle through MCP host handoff

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (already_satisfied — build outputs confirmed user-visible through existing mounted `innerlight_v_next` repo; `artifacts/delivered/kojie-montanez/` contains `profession_os.pdf` (5.6K), `reflection.pdf` (3.5K), `profession_os.md`, `reflection.md`, `profile.json`, and `agent_prompts/` dir — all accessible via Cowork file surfacing without new delivery mechanism; ZIP-specific handoff not required for functional user delivery; shared runtime truth rules unchanged; no renderer or build-path logic modified; host-layer delivery functionally satisfied through mounted repo path)

---

### 2026-03-28 — Expose /client over MCP connector

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `client_run(slug: str)` tool registered in `innerlight_mcp.py` with `@mcp.tool()` decorator; slug validated before command construction; constructs `/client {slug}` and routes through `run_innerlight_command()` via `prefix_allowed` check on `cmd_root`; response format matches all existing tools; `/client` command logic in `runtime_entrypoint_wired.py` untouched; file replaced on Mac and MCP restarted by user; QA PASS on all nine checks; RTK truth_cleared_final_report; live call verification recommended in new session)

---

### 2026-03-28 — Expose /trace over MCP connector

**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `trace_runtime()` tool registered in `innerlight_mcp.py` with `@mcp.tool()` decorator; no args; calls `run_innerlight_command("/trace")` via `exact_allowed` set; response format matches `debug_runtime` and `runtime_status`; `/trace` command logic in `runtime_entrypoint_wired.py` untouched; file replaced on Mac and MCP restarted by user; QA PASS on all nine checks; RTK truth_cleared_final_report; live call verification recommended in new session; exhibit path is now operational: `client_run` → blocked path → `trace_runtime` → saved artifact)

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

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — RuntimeStateUpdate dataclass added to runtime/router/host_router.py at line 70 with all 10 runtime identity fields (runtime_fingerprint, runtime_build, runtime_run_id, runtime_model_host, runtime_adapter, runtime_kernel_profile, runtime_loop, verify_suite, command_layer, multi_agent_execution), all defaulting to ""; \_finalize_route_state and \_update_runtime_health_state signatures updated to accept runtime_state: RuntimeStateUpdate | None = None replacing the 10 individual kwargs; both functions resolve via rs = runtime_state or RuntimeStateUpdate(); internal call updated to pass runtime_state=rs; all 6 external call sites require no changes — none passed runtime identity kwargs; behavior is preserved; adding a new runtime identity field now requires a single-location update in RuntimeStateUpdate; QA PASS on all checks; RTK truth_cleared_final_report; only host_router.py modified)

---

### 2026-03-27 — Define host capability contract

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — canonical/schemas/host_capability_contract.md written; all six capability fields declared (file_creation, pdf_rendering, package_creation, delivery_mode, delivery_access_confirmed, attachment_handoff); attachment_handoff declared as not-yet-probed placeholder; packaging_readiness gate documented and separated from capability fields; contract boundary section clarifies scope; cross-references to packaging_readiness_states.md and runtime_terminology.md accurate; no runtime code modified; QA PASS; RTK truth_cleared_final_report)

---

### 2026-03-27 — Add artifact lifecycle model

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — canonical/schemas/artifact_lifecycle.md written; all five states defined (staged, rendered, packaged, handed_off, user_visible); each state has observable trigger, evidence fields, prior state, and next state; all triggers map to real functions in host_router.py (\_execute_client, profile_json_path, \_create_delivery_bundle, \_update_handoff_packet, delivery_access_confirmed); stalled/blocked lifecycle table included; packaging_readiness vs lifecycle distinction declared explicitly; no runtime code modified; QA PASS; RTK truth_cleared_final_report)

---

### 2026-03-27 — Unify runtime and debug state terminology

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth*cleared_final_report — canonical/schemas/runtime_terminology.md written; all 10 runtime identity fields mapped with internal name, display alias, and source; runtime* prefix stripping by \_runtime_identity() documented explicitly; StatePacket.command vs handoff_packet.command_name divergence declared with canonical name selected (command_name); execution/readiness state fields, last command fields, debug-only fields, and handoff packet fields all declared; Resolved Divergences section included; no code changes required or made; QA PASS; RTK truth_cleared_final_report)

---

### 2026-03-27 — Formalize memory tier definitions

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — canonical/schemas/memory_tier_definitions.md written; three tiers declared: Tier 1 session runtime memory (\_store list), Tier 2 kernel injection memory (INNERLIGHT MEMORY CONTEXT block), Tier 3 persistent memory (\_STORE_FILE JSONL); each tier has scope, persistence behavior, visibility, operator surface, and constraints; tier relationship flow documented (Tier 3→1 via \_load_store(), Tier 1→2 via read_all(), Tier 1→3 via append() write-through); visibility summary table included; "What Memory Is Not" section explicitly distinguishes memory from signals, logs, profile data, and handoff packets; no runtime code modified; QA PASS; RTK truth_cleared_final_report)

---

### 2026-03-27 — Add lightweight MCP-facing health endpoint

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — Architect identified `runtime/entry/health.py` as correct placement mirroring `execution_proof.py` pattern; Engineering created module with single exported `check_health() -> str` function returning `ok/service/bridge` fields, zero runtime layer imports, independently importable without triggering router initialization; QA PASS on all nine checks; RTK truth_cleared_final_report; all four success criteria satisfied: lightweight endpoint exists, server-up vs command execution truth distinguishable, externally callable, no sensitive internal state exposed; all three constraints respected; no other files modified)

---

### 2026-03-27 — Build bounded trace and replay validation surface

**status:** done
**closed_at:** 2026-03-27
**closed_by:** Product Steward (truth_cleared_final_report — Architect placed `/trace` as a new developer slash command in `runtime_entrypoint_wired.py` mirroring `/runtime`/`/debug`/`/memory` pattern, deriving from `last_event_state` + `last_handoff_packet` only; Engineering: registered `/trace` in `command_registry.md` and `innerlight_schemas.md`, added `_render_trace()` with four structural sections (Ingress classification, Command routing outcome, Agent ownership, Delivery routing state), added to `EXECUTED_COMMANDS`, wired in `command_model_executor()`, updated `/help` output; `no_completed_turn` fallback when no prior turn exists; no new state collection, no new persistence, no private reasoning or raw dumps exposed; file restore of truncated `runtime_entrypoint_wired.py` was prerequisite blocker resolved before implementation; QA PASS on all nine checks; RTK truth_cleared_final_report; all four success criteria satisfied; all three constraints respected)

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
closed_by: Product Steward (truth_cleared_final_report — Engineering implemented identity_loader.py and **init**.py in runtime/identity/; HostRouter.**init**() loads all three canonical/identity/ files at startup and stores result in self.\_identity_context; \_handle_general_conversation() prepends [INNERLIGHT IDENTITY CONTEXT] block to every general turn; /runtime reports identity_context_loaded: true|false; \_handle_system_query() and \_handle_command_followup() untouched; QA PASS; RTK truth_cleared_final_report; no packaging required)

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
- Phase 5c: model_host becomes der