# Work Queue

## WQ-039 — Investigate bounded_query() recency window

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** Fix confirmed: `results = results[-limit:]` at `runtime/memory/memory_retrieval.py` line 84 — returns newest N events, preserving chronological order within window. Raw store unchanged. 7 explicit tests in `test_memory_retrieval.py` covering: newest N, in-window order, limit > total, no limit, limit=1, empty store, filter + limit. Review verdict: approved. Fix is correct, bounded, and explicitly protected by tests.
- **priority:** P1
- **signal:** validation
- **owner:** Architecture / Engineering
- **source:** live_observation
- **goal:**
  - Determine whether `bounded_query()` should default to returning the most recent N memory events instead of the oldest N, and document the current behavior, expected behavior, and any low-risk correction path.
- **tasks:**
  - Inspect current `bounded_query()` behavior and confirm whether results are oldest-first, newest-first, or insertion-order
  - Verify whether the current behavior is intentional, inherited, or accidental
  - Document how the current window affects operator visibility in live use
  - Identify whether changing the default return order would affect any existing command, harness, or audit assumptions
  - Propose one of: no change / safe default flip to newest-first / explicit parameterized ordering with current default preserved
  - If a correction is recommended, define the smallest possible implementation and test surface
- **files_to_review:**
  - `runtime/memory/memory_access.py`
  - Any memory status command path using bounded queries
  - Any tests or harness logic that depend on current ordering
- **success_criteria:**
  - Current `bounded_query()` ordering is confirmed with evidence
  - Impact of current ordering on live operator use is documented
  - Downstream dependencies on current behavior are identified
  - A recommendation is made that does not silently alter architectural guarantees
  - If implementation is proposed, it is explicitly scoped as a bounded retrieval behavior change only
- **constraints:**
  - Do not change raw storage order or memory architecture
  - Do not change event semantics or filtering behavior in this ticket
  - Any implementation must be limited to retrieval-window behavior
  - Any hard behavioral default change requires explicit review before merge

## WQ-040 — Investigate `/verify` why-field classification

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** Root cause: `already_verified` check used `for e in []` (hardcoded empty iterator — guard never fired). Fix: `_session_start_index` anchor added to `memory_store.py` after `_load_store()`; `session_events()` returns in-process events only; `host_router.py` callsite updated to `_mem_session_events()`. `/verify` why-label now fires exactly once per process run. 5 explicit tests in `test_memory_store_session.py` covering first-in-session, second-in-session, new session after prior, prior-volume false-negative, and current-session detection under load. Schema unchanged, raw store unchanged. Review verdict: approved.
- **priority:** P2
- **signal:** validation
- **owner:** Architecture / Engineering
- **source:** live_observation
- **goal:**
  - Determine why repeated `/verify` events are receiving the same "first verified proof of runtime behavioral correctness this session" `why` label, and define a bounded correction path if the label is stale after the first event.
- **tasks:**
  - Inspect the current `why` classification logic for `/verify` events
  - Confirm whether the "first verified proof…" label is intended to apply only to the first `/verify` in a session
  - Identify how session scope is currently determined for this label
  - Verify whether repeated `/verify` calls in the same session should receive a different `why`, no `why`, or a repeat-verification label
  - Document whether the issue is: stale session-state logic / classifier simplification / or expected behavior needing better naming
  - If correction is recommended, propose the smallest possible label logic adjustment
- **files_to_review:**
  - `/verify` event creation/classification logic
  - Any `why` classifier or event labeling module
  - Session-scope / session-state logic related to runtime verification
  - Existing tests covering `/verify` event labeling
- **success_criteria:**
  - Current `/verify` `why` behavior is confirmed with evidence
  - Intended meaning of the current label is documented
  - Gap between intended and actual labeling is clearly stated
  - A bounded correction path is proposed if needed
  - No changes are made to raw event architecture or verification proof flow in this ticket
- **constraints:**
  - Do not change `/verify` execution proof behavior
  - Do not change raw event storage model
  - Do not broaden this into semantic filtering or retrieval logic
  - Any label logic change must preserve audit clarity
  - Any hard change to event semantics requires explicit review before merge

## WQ-041 — Investigate operational-event dominance in memory retrieval surfaces

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-03-31
- **priority:** P2
- **signal:** validation
- **owner:** Architecture / Engineering
- **source:** live_observation
- **resolution:** Investigation complete. Dominance confirmed: 26/26 events operational, 0 semantic (verified against memory_events.jsonl). Retrieval layer correctly identified (bounded_query() unfiltered). Schema mismatch documented (event_filter.py reads payload.what; store is flat what). No-change is the correct outcome — filtering an all-operational store would produce empty retrieval output, not improved relevance. Filter deferred to WQ-042+ when semantic events exist. Raw store unchanged. Proposed fix corrected (undefined limit reference removed; cap semantics explicit). Review verdict: approved.
- **goal:**
  - Assess whether repeated operational events such as `/verify` are dominating visible memory retrieval surfaces, and define whether a retrieval-layer or projection-layer filtering rule is warranted without changing raw recording behavior.
- **tasks:**
  - Measure the proportion of operational vs. semantic events in current visible memory windows
  - Confirm whether repeated `/verify` events are overwhelming retrieval usefulness in practice
  - Distinguish clearly between: raw event recording / retrieval display behavior / semantic projection/filtering behavior
  - Identify whether this issue should be addressed at: retrieval surface only / projection/filtering layer / or not at all
  - Review consistency with existing WQ-035 direction: raw remains complete; exclusion happens only in derived/projection or retrieval logic
  - If action is recommended, propose the smallest non-architectural filtering or display rule
- **files_to_review:**
  - `runtime/memory/memory_access.py`
  - `runtime/memory/memory_retrieval.py`
  - Any semantic filtering or event classification rules already in place
- **success_criteria:**
  - Operational-event dominance is confirmed or disproven with evidence
  - The layer at which the issue exists is clearly identified
  - Any proposed mitigation preserves full raw recording
  - Recommendation is limited to retrieval/projection behavior, not storage architecture
  - If implementation is proposed, it is explicitly scoped and review-gated
- **constraints:**
  - Do not suppress or rewrite raw `/verify` events
  - Do not change memory architecture in this ticket
  - Do not assume semantic filtering should be applied without confirming the correct layer
  - Any mitigation must preserve traceability and audit honesty
  - Any hard change requires explicit review before implementation

## WQ-042 — Add `allowed-tools` per-skill gating

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-03-31
- **prerequisite:** WQ-052
- **priority:** P3
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** claude_code_gap_analysis
- **resolution:** Full allowed-tools enforcement path established: canonical/schemas/skill_schema.md (field contract), runtime/skills/skill_loader.py (parser + SkillMetadata + UNRESTRICTED sentinel), HostRouter._active_skill instance state (default None), set_active_skill() / clear_active_skill() (type-guarded mutation boundary), _skill_dispatch_hook (3 pass paths, 1 block path), call site using self._active_skill, /debug reflecting live skill context. Enforcement reachable and verified across 5+ cases. Backward compatible when _active_skill=None. Review verdict: approved.
- **goal:**
  - Introduce tool-level access control at the skill boundary to prevent unintended capability expansion as skill count grows.
- **context:**
  - Skills currently have no restriction on which tools they can invoke. Claude Code's SKILL.md schema declares `allowed-tools` as a whitelist. InnerLight's SKILL.md schema does not.
- **tasks:**
  - Extend SKILL.md schema: add optional `allowed-tools: [tool_name_1, ...]` field
  - Update skill loader to parse and store `allowed-tools`
  - Enforce at dispatch layer: if tool ∉ allowed-tools → block execution
  - Default: if `allowed-tools` not defined → current unrestricted behavior (backward compatible)
- **files_to_review:**
  - Skill loader in InnerLight
  - Dispatch layer in `host_router.py`
  - Existing SKILL.md files
- **success_criteria:**
  - Skill with restricted tool list cannot access non-listed tools
  - Existing skills without `allowed-tools` continue to function unchanged
  - `/debug` reflects allowed tool scope per active skill
- **constraints:**
  - No change to tool implementations
  - Enforcement must occur before execution
  - Must be fully backward compatible
  - Any implementation requires explicit review before merge

## WQ-052 — Establish minimal skill infrastructure (prerequisite for WQ-042)

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-03-31
- **priority:** P3
- **signal:** structural_design
- **primary_owner:** Architect / Engineering
- **source:** WQ-042 blocker — prerequisite missing
- **unblocks:** WQ-042
- **resolution:** Minimal skill infrastructure created: canonical/schemas/skill_schema.md (SKILL.md field contract with validation rules), runtime/skills/__init__.py + runtime/skills/skill_loader.py (parser + validator, UNRESTRICTED sentinel, SkillLoadError), _skill_dispatch_hook stub in host_router.py (line 883, unconditional no-op, 0 conditionals). No enforcement logic, no behavior change. Dependency direction schema → loader → router confirmed. WQ-042 unblocked. Review verdict: approved.
- **goal:**
  - Create the minimal skill infrastructure in InnerLight that WQ-042 requires: a canonical SKILL.md schema document, a skill loader module, and a dispatch integration point in the runtime. WQ-042 (`allowed-tools` gating) cannot be implemented until this foundation exists.
- **tasks:**
  - Define canonical SKILL.md schema: required fields, optional fields (including `allowed-tools`), and documented defaults
  - Create skill loader module: parses SKILL.md files, stores parsed skill metadata at load time
  - Identify and document the dispatch integration point in `host_router.py` where per-skill tool gating should be enforced
  - Ensure loader default: if `allowed-tools` is absent, behavior is unrestricted (backward compatible when WQ-042 is wired)
- **files_to_create:**
  - `canonical/schemas/skill_schema.md` (SKILL.md field definitions)
  - `runtime/skills/skill_loader.py` (loader module)
- **files_to_modify:**
  - `runtime/router/host_router.py` (document/stub dispatch integration point only — no gating logic yet)
- **success_criteria:**
  - SKILL.md schema is documented in canonical/schemas/
  - Skill loader can parse a SKILL.md file and return structured skill metadata
  - Dispatch integration point is identified and documented (stub acceptable)
  - WQ-042 can proceed as an extension task once this ticket closes
- **constraints:**
  - Do not implement `allowed-tools` enforcement in this ticket — that belongs to WQ-042
  - Do not change existing tool implementations or command behavior
  - Loader must be backward compatible: absent `allowed-tools` field = unrestricted
  - Any schema definition requires explicit review before merge
  - Keep scope minimal — only what WQ-042 needs to proceed

## WQ-043 — Introduce minimal permission flow (allow / deny / ask)

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-04-01
- **priority:** P2
- **signal:** structural_design
- **primary_owner:** Engineering
- **source:** claude_code_gap_analysis
- **goal:**
  - Add a formal execution gate before tool dispatch. Current system dispatches tools implicitly with no permission boundary.
- **context:**
  - Claude Code uses a 5-step permission flow. InnerLight has no equivalent gate. Retrofitting this later will be significantly harder.
- **tasks:**
  - Add `permission_check()` in `host_router.py` before tool execution
  - Define 3 states: allow → proceed / deny → block + return reason / ask → require explicit confirmation (stubbed initially)
  - Produce structured output per decision: decision, reason, tool_name
  - Integrate into all tool dispatch paths
  - Surface permission decision in `/debug`
- **files_to_review:**
  - `runtime/router/host_router.py`
  - `runtime/entry/runtime_entrypoint_wired.py`
  - `/debug` render path
- **success_criteria:**
  - At least one tool path is gated by permission_check()
  - Permission decision is visible in `/debug`
  - No tool executes without passing permission_check()
- **constraints:**
  - No ML / auto-mode in this version
  - No queuing system yet (keep minimal)
  - Must not break existing tool behavior
  - Any implementation requires explicit review before merge

## WQ-044 — Formalize AppState as explicit shared context object

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-04-01
- **priority:** P2
- **signal:** structural_design
- **primary_owner:** Engineering
- **source:** claude_code_gap_analysis
- **goal:**
  - Replace implicit state passing in `host_router.py` with a defined runtime context object passed explicitly into tool invocation and routing decisions.
- **context:**
  - State currently flows implicitly through `host_router.py`, creating coupling and reducing observability. Claude Code's `AppState` pattern is the reference.
- **tasks:**
  - Define `AppState` object with: runtime metadata, session context, bounded tool context
  - Pass AppState explicitly into tool invocation and routing decisions
  - Define read/write boundaries (tools: read-only initially)
  - Expose limited AppState snapshot in `/debug` output
- **files_to_review:**
  - `runtime/router/host_router.py`
  - `runtime/entry/runtime_entrypoint_wired.py`
  - `/debug` render path
- **success_criteria:**
  - Tools receive state via AppState, not ad-hoc injection
  - `/debug` shows structured AppState snapshot
  - No direct global state access in tool execution path
- **constraints:**
  - Do not expand state surface unnecessarily
  - Avoid circular dependencies
  - Backward compatible — existing tool behavior unchanged
  - Any implementation requires explicit review before merge

## WQ-045 — Enable InnerLight as MCP server

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-04-01
- **priority:** P2
- **signal:** structural_design
- **primary_owner:** Engineering
- **source:** claude_code_gap_analysis
- **goal:**
  - Allow InnerLight to act as a tool within external agent orchestration systems by exposing a controlled MCP server entrypoint.
- **context:**
  - Currently InnerLight consumes MCP but cannot participate as a server in chained agent workflows. Claude Code ships `mcp.ts` as the reference pattern.
- **tasks:**
  - Add MCP server entrypoint (reference: `src/entrypoints/mcp.ts` in Claude Code)
  - Define exposed tool surface (limited, controlled subset of commands)
  - Map internal commands → MCP tool schema
  - Implement request → dispatch → response loop
  - Add basic capability gating at the server boundary
- **files_to_review:**
  - `innerlight_mcp.py`
  - `runtime/router/host_router.py`
  - `canonical/schemas/`
- **success_criteria:**
  - External client can connect to InnerLight as MCP server
  - At least one tool callable end-to-end
  - Tool execution respects existing runtime constraints
- **constraints:**
  - No full registry integration in initial version
  - No OAuth required in initial version
  - Must not expose unrestricted tool access
  - Any implementation requires explicit review before merge

## WQ-053 — Add send-time state integrity check (approved vs outbound)

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-01
- **priority:** P1
- **signal:** structural_design
- **primary_owner:** Engineering
- **source:** session_derivation
- **goal:**
  - Guarantee that the state approved through the gate chain is the state that actually gets sent. Detect and surface any drift between approved_state and outbound_state at send time.
- **context:**
  - The current system enforces gates (permission → skill → execution) and makes state explicit (AppState). The final unguarded gap is: nothing currently verifies that what exits the system matches what entered the gate chain. Silent mutation between approval and send is the failure mode this ticket closes.
- **tasks:**
  - Define `approved_state` capture point: the state snapshot taken after all gates pass and before execution begins
  - Define `outbound_state` capture point: the state snapshot at the moment the response is finalized for send
  - Implement comparison: v1 can be hash-based or structured diff — keep it simple
  - Define mismatch handling: block (strict) or flag-and-log (permissive) — permissive default for v1, strict opt-in
  - Surface integrity check result in `/debug`
  - Store last integrity result on AppState
- **files_to_review:**
  - `runtime/router/host_router.py`
  - `runtime/router/app_state.py`
  - `runtime/entry/runtime_entrypoint_wired.py`
- **success_criteria:**
  - Approved state is captured after gates pass
  - Outbound state is captured at send time
  - Mismatch between the two is detected and surfaced
  - `/debug` shows integrity check result
  - No silent drift between approved and sent state
- **constraints:**
  - v1 comparison can be simple — hash or string equality; no ML or fuzzy matching
  - Permissive default (flag, do not block) — strict mode is opt-in
  - Must not change existing gate behavior or routing logic
  - AppState is the natural home for integrity result storage
  - Any implementation requires explicit review before merge
- **dependencies:**
  - WQ-043 — permission gate (provides the gate-pass boundary)
  - WQ-044 — AppState (provides the state container)

## WQ-046 — Add semantic continuity extraction layer

- **date:** 2026-03-31
- **status:** closed
- **closed_date:** 2026-04-01
- **priority:** P1
- **signal:** structural_design
- **primary_owner:** Engineering
- **source:** gap_analysis + live_observation
- **core_contract:** InnerLight must carry forward durable semantic facts through a bounded persistent context layer that is injected before the recent-event window and kept structurally separate from operational replay.
- **goal:**
  - Carry forward durable user- and project-relevant context across sessions by extracting semantic signal from the event stream and injecting it at session start.
- **context:**
  - InnerLight currently persists events and exposes recent operational state, but does not extract durable semantic facts from those events for reuse in later sessions. Recent-event injection preserves recency, not relevance. This creates continuity loss when important signal falls below the recency horizon. The `semantic-event-classifier` skill already provides directional signal/noise classification — this ticket is a wiring and continuity architecture problem, not a net-new classifier problem.
- **command_surface_decision:**
  - `/remember` is introduced by this ticket as a deliberate, explicit command-surface addition — not an implementation detail.
  - It is the v1 extraction trigger. It must be:
    - added to the canonical command registry in `host_router.py`
    - added to command schema / docs
    - described as the explicit trigger for semantic continuity extraction
    - marked as introduced by WQ-046
    - reflected in MCP/host exposure policy
  - Session-end and context-pressure triggers are deferred to v2.
- **design:**
  - Introduce a continuity layer with four components:
    1. **extraction trigger** — explicit `/remember` command (v1 only; session-end and context-pressure deferred to v2)
    2. **extraction pass** — classify events for durable semantic value via `semantic-event-classifier`; exclude operational noise
    3. **write target** — `persistent_context.md`, one fact per YAML-frontmatter block
    4. **session-start injection** — inject persistent context (bounded) before recent-event window
- **write_target_format:**
  - File: `persistent_context.md`
  - One fact per block with YAML frontmatter:
    ```yaml
    ---
    fact_id: <hash>
    extracted_at: <ISO 8601>
    source_session: <session_id>
    ---
    <human-readable fact>
    ```
  - Human-editable; diffs cleanly; explicit pruning by block deletion
- **injection_order:**
  1. persistent context *(bounded — max 10 facts at session start, v1)*
  2. recent event window *(bounded_query Tier 2 cap, post WQ-039)*
  3. live session input
  - Bound is by **fact count** (not line count)
- **dedup_authority:**
  - Primary: `fact_id` = sha256 of normalized fact text
  - Normalization rules: trim whitespace, lowercase, collapse multiple spaces to one
  - Fallback: normalized content hash when fact_id absent
  - Extraction tracks `last_extracted_session` per session to prevent double extraction
- **write_semantics:**
  - v1 is **append-only**. Facts are never automatically replaced or upgraded.
  - A meaningfully changed fact is a new fact (new content → new hash → new fact_id).
  - Stale or superseded facts are retired by **human pruning** (block deletion).
  - Supersession/replacement semantics are deferred to v2 and would require a separate stable `topic_key`.
  - The 10-fact cap creates natural pressure for review without enabling silent truth mutation.
- **tasks:**
  - Define extraction trigger point
  - Implement semantic extraction pass (reference: `innerlight-skills:semantic-event-classifier`)
  - Implement `persistent_context.md` writer with YAML-frontmatter fact blocks
  - Implement dedup check (fact_id → content hash fallback)
  - Track `last_extracted_session` to prevent re-extraction of same session
  - Wire persistent context injection at session start ahead of `bounded_query()` window
  - Expose fact count + last extraction timestamp in `/debug` (metadata only — no content dump)
- **files_to_review:**
  - `runtime/memory/memory_retrieval.py`
  - `runtime/memory/memory_access.py`
  - `runtime/entry/runtime_entrypoint_wired.py`
  - `canonical/schemas/memory_tier_definitions.md`
- **success_criteria:**
  - A semantic fact introduced in one session surfaces in a later session even if below the recent-event horizon
  - Operational noise is excluded from persistent context
  - Persistent context is injected before event-window replay at session start
  - Duplicate extractions are prevented via fact_id or content hash
  - Double extraction of the same session is prevented via `last_extracted_session` tracking
  - `/debug` shows fact count + last extraction timestamp; no content dump
  - v1 injection cap: max 10 facts
- **constraints:**
  - Do not replace raw event store
  - `/remember` is a deliberate command-surface addition — must be registered in the canonical command registry before implementation
  - Write path is append-only; no automatic fact replacement or upgrade in v1
  - Normalization before hashing: trim, lowercase, collapse spaces
  - `last_extracted_session` tracking lives in `runtime_state/memory/persistent_context_meta.json`, not in `persistent_context.md`
  - Extraction must distinguish semantic signal from operational noise
  - Continuity layer must remain auditable and bounded
  - Any implementation requires explicit review before merge
- **dependencies:**
  - WQ-039 — recency window fix must be merged first
  - WQ-042 — `allowed-tools` per-skill gating
  - WQ-043 — minimal permission flow
  - WQ-044 — explicit AppState formalization

## WQ-047 — Implement Signal Runtime Engine

- **date:** 2026-03-26
- **status:** closed
- **closed_date:** 2026-04-01
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** innerlight_work_queue_tickets.md
- **goal:**
  - Implement signal processing pipeline: Read → Clarify → Self-evaluate → Collapse → Archetype mapping → Response
- **success_criteria:**
  - Only one dominant signal per cycle
  - Clarification occurs internally until signal is singular
  - No multi-signal responses
  - Archetype mapping follows canonical table
  - Response types limited to: clarify, reflect, resolve
- **constraints:**
  - No UI exposure of signal logic
  - No archetype labels in output
  - No blending behavior

## WQ-048 — Implement Home and Chat Surfaces

- **date:** 2026-03-26
- **status:** closed
- **closed_date:** 2026-04-01
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** innerlight_work_queue_tickets.md
- **resolution:** Implementation confirmed in `server/main.py`. Home screen delivers headline ("A space to think clearly"), subtext, and CTA. CTA routes to Chat via `showView('chat')` (CTA fix applied — was `console.log`). Chat accepts freeform input via `POST /chat`, routes through `SignalEngine.process()` → `handle_user_turn()`, renders responses with pre-wrap color-coded output. Sidebar: Home + Chat always active; Agents + Sessions start dimmed, unlock progressively on resolution. No onboarding flow. No system explanation. No signal logic, archetype labels, or runtime mechanics exposed in UI. QA: 9/9 checks passed. RTK: 6/6 truth checks passed. Full role chain completed.
- **goal:**
  - Build Home and Chat interfaces
- **success_criteria:**
  - Home contains headline, subtext, CTA
  - CTA routes to Chat
  - Chat accepts freeform input
  - Chat renders system responses correctly
  - Sidebar menu present with correct states
- **constraints:**
  - No onboarding flow before Chat
  - No system explanation in UI

## WQ-049 — Implement Agent Reveal and Management System

- **date:** 2026-03-26
- **status:** closed
- **closed_date:** 2026-04-01
- **resolution:** End-state already satisfied. All success criteria confirmed present in `server/main.py`: inline agent reveal on resolution (`_get_or_reveal_agent()` called in `/chat`, `agent_reveal` field in response); menu unlock after first reveal (`/state` → `agents_unlocked: len(_AGENTS) > 0`); progressive reveal with no preload (enforced in code and comments); CRUD supported (`PATCH /agents/{agent_id}`, `DELETE /agents/{agent_id}`). Closed without new implementation. Routed by Product Steward as already resolved.
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** innerlight_work_queue_tickets.md
- **goal:**
  - Implement agent generation, reveal, and management
- **success_criteria:**
  - Agent revealed inline after resolution
  - Agents menu activates after first reveal
  - Agents appear progressively (not preloaded)
  - CRUD operations supported (update, delete)
- **constraints:**
  - No manual agent creation
  - No archetype exposure
  - Max agents: 7

## WQ-050 — Implement Sessions Timeline

- **date:** 2026-03-26
- **status:** closed
- **closed_date:** 2026-04-01
- **resolution:** End-state already satisfied. All success criteria confirmed in `server/main.py`: sessions stored as signal + resolution pairs (lines 359–364); no transcript storage (only `signal`, `resolution`, `timestamp`, `tag` fields); timeline view renders via `renderSessions` + `fetchAndRenderSessions` + `sessions-view` div; optional tag and timestamp present (`tag: None`, `timestamp: _now_iso()`); no chat history or system internals exposed. Closed without new implementation. Routed by Product Steward as already resolved.
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** innerlight_work_queue_tickets.md
- **goal:**
  - Build sessions page storing signal → resolution pairs
- **success_criteria:**
  - Each session contains signal + resolution
  - No transcript storage
  - Timeline view renders correctly
  - Optional tag and timestamp present
- **constraints:**
  - No chat history display
  - No system internals exposed

## WQ-051 — Implement Persistence Layer

- **date:** 2026-03-26
- **status:** closed
- **closed_date:** 2026-04-01
- **resolution:** End-state already satisfied. All success criteria confirmed in `server/main.py`: agents persist via `_save_agents()` → `agents.json` (lines 151–159), sessions persist via `_save_sessions()` → `sessions.json` (lines 161–167), both loaded at startup via `_load_state()` (line 172); menu unlock states derived from persisted data at `/state` endpoint (lines 301–309); no signal candidates, evaluation scores, or internal state structures exposed or stored. Closed without new implementation. Routed by Product Steward as already resolved.
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** innerlight_work_queue_tickets.md
- **goal:**
  - Persist agents, sessions, and minimal chat state
- **success_criteria:**
  - Agents persist across sessions
  - Sessions persist correctly
  - Menu unlock states persist
  - No internal runtime data exposed or stored for UI
- **constraints:**
  - Do not persist signal candidates or evaluation scores
  - Do not expose internal state structures

## WQ-054 — Implement Multi-Tenant Isolation Layer

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-01
- **resolution:** Implemented in `server/main.py`. `_AGENTS`, `_SESSIONS`, and `_prior_signal` globals replaced with `_TENANT_AGENTS`, `_TENANT_SESSIONS`, and `_TENANT_PRIOR_SIGNAL` keyed by user_id. Added `_user_agents()`, `_user_sessions()`, and `_safe_user_id()` helpers. Persistence namespaced to `agents_{user_id}.json` / `sessions_{user_id}.json`. All five endpoints (`/agents`, `PATCH /agents/{id}`, `DELETE /agents/{id}`, `/sessions`, `/state`, `/chat`) accept `X-User-Id` header (default: `"default"`). QA passed. Truth-cleared.
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** product_decision
- **goal:**
  - Add user/tenant isolation for runtime state, agents, sessions, and persisted UI-facing data so the product surface can safely support more than one user
- **success_criteria:**
  - Agents are stored per user/tenant, not in a single global store
  - Sessions are stored per user/tenant, not in a single global store
  - `_prior_signal` is tracked per user/session, not as a global runtime variable
  - Persistence files or storage keys are namespaced by user/tenant
  - Runtime request handling can accept and carry user context
  - No cross-user leakage of agents, sessions, signal history, or minimal chat state
- **constraints:**
  - Do not expose signal candidates, internal pipeline state, or runtime mechanics
  - Do not redesign SignalEngine or ConversationMediator logic
  - Do not migrate runtime out of Python/FastAPI
  - Preserve current runtime authority boundaries
  - Keep implementation compatible with existing staged/delivered profile structure
- **notes:**
  - Current system is single-tenant; `_AGENTS`, `_SESSIONS`, and `_prior_signal` are all global
  - WQ-055 (UI Shell Stack) should not ship for multi-user production usage until this is complete
  - This ticket is a prerequisite for production-safe execution of sessions and persistence features

## WQ-055 — Implement UI Shell Stack

- **date:** 2026-04-01
- **status:** closed
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** product_decision
- **goal:**
  - Build the InnerLight product shell using a frontend stack that cleanly layers over the existing FastAPI runtime
- **success_criteria:**
  - Frontend stack is Vite + React Router + Tailwind + shadcn/ui
  - Routes exist for `/`, `/chat`, `/agents`, and `/sessions`
  - Frontend operates as a thin client over existing FastAPI/runtime endpoints
  - No backend/runtime logic is duplicated in the frontend layer
  - Local dev proxy to FastAPI is configured
- **constraints:**
  - Keep FastAPI runtime as the backend
  - Do not introduce Next.js SSR or API route layer
  - Do not migrate runtime logic out of Python
  - Do not expose signal internals, archetype labels, or runtime mechanics in the UI
  - Keep routing/page responsibility in frontend only
  - Preserve current runtime authority boundaries
- **notes:**
  - WQ-054 (Multi-Tenant Isolation Layer) is a prerequisite for production-safe execution of this ticket
  - WQ-055 establishes the correct frontend shell for WQ-048, WQ-050, and WQ-051 follow-through

## WQ-025 — Multi-provider stabilization baseline

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** All 5 live providers verified clean — `/verify` confirmed with unique execution proof on each: claude (e8a5ad2c), gpt (4a6261dc), grok (01836f1c), gemini (89059fd0), llama (8a8b6516). Zero regressions. Registry tiers match observed shim behavior: claude/gpt → implemented; grok/gemini/llama → partial. Baseline frozen at 2026-03-30T02:41Z. Provider Layer stable at 4 of 5 runtime-class denominator live.
- **priority:** P1
- **signal:** validation
- **owner:** QA / Runtime Truth Keeper
- **goal:**
  - Run `/runtime`, `/debug`, `/verify` across all 5 live providers (Claude, GPT, Grok, Gemini, Llama); confirm registry tiers match reality; record current state as the verified stable provider baseline
- **success_criteria:**
  - All 5 providers return clean `/runtime`, `/debug`, `/verify` results
  - Registry tier for each provider matches observed shim behavior
  - No regressions from Gemini + Llama landing
  - Baseline recorded in resolution
- **constraints:**
  - Observation only — no implementation changes
  - Any regression found must be reported explicitly, not silently fixed

## WQ-026 — DeepSeek go/no-go decision

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Decision: Option A — keep deferred. DeepSeek remains in the runtime-class denominator as a deferred future provider. No implementation ticket opened. Rationale: architecture fully proven across 5 live providers; DeepSeek adds no new structural capability at this stage — it would land as partial via the same shim pattern; governance constraints from WQ-024 unchanged; implementing now is expansion not closure. Provider Layer active baseline locked at Claude/GPT/Grok/Gemini/Llama (WQ-025). DeepSeek re-entry condition: governance constraints lift or a specific product need requires it.
- **priority:** P2
- **signal:** structural_design
- **owner:** Architect / Product Steward
- **goal:**
  - Decide whether to implement DeepSeek and complete the Provider Layer denominator, or formally defer it and treat Provider Layer as complete for active runtime-class providers
- **success_criteria:**
  - Explicit go or no-go decision recorded
  - If go: WQ created with implementation scope
  - If no-go: Provider Layer declared complete at 4 of 5 with rationale
- **constraints:**
  - Decision must be evidence-based — not aspirational
  - Do not open a build ticket without a credible implementation path

## WQ-024 — Constrained provider classification review

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Architect decision: (1) Provider Layer denominator = runtime-class providers only — those with a real shim or credible shim path; product-boundary-constrained providers excluded. (2) Copilot → registry_only preserved, excluded from runtime maturity denominator — no independent Copilot API surface exists; blocker is Microsoft product boundary, not InnerLight engineering gap. (3) DeepSeek → registry_only preserved, included in denominator as deferred runtime-class provider — OpenAI-compatible API exists, shim is technically feasible, governance constraints defer but do not disqualify. (4) No new tier values added to registry.py — existing 3-tier model sufficient; classification lives in maturity map and WQ resolution. (5) Runtime-class denominator = 5: claude, gpt, grok, gemini (WQ-022), deepseek (deferred) + llama (WQ-023, on registration). WQ-022 and WQ-023 each advance numerator by 1 when verified.
- **priority:** P2
- **signal:** structural_design
- **owner:** Architect
- **goal:**
  - Decide how Copilot and DeepSeek should be classified in the Provider Layer given current connector limitations
- **context:**
  - Both providers appear constrained by product boundaries rather than InnerLight engineering gaps
  - Treating them as straightforward implementation-ready providers muddies the Provider Layer maturity denominator
  - Need an honest classification decision before WQ-022 / WQ-023 can use a clean denominator baseline
- **scope:**
  - Review Copilot limitations
  - Review DeepSeek limitations
  - Decide whether each should remain `registry_only`, move to a constrained-provider class, or be excluded from the runtime maturity denominator
  - Clarify whether the Provider Layer row measures all registered providers or only viable runtime-class providers
- **inputs:**
  - `runtime/providers/registry.py`
  - Provider maturity map definition
  - Observed connector limitations for Copilot / DeepSeek
- **success_criteria:**
  - Classification decision recorded for Copilot and DeepSeek
  - Provider Layer denominator explicitly defined
  - Registry and maturity-map interpretation aligned
- **constraints:**
  - Do not force either provider into `implemented` or `partial` without real runtime support
  - Do not muddy runtime-class provider meaning
  - Keep the Provider Layer denominator honest

## WQ-022 — Gemini provider runtime support

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Gemini host shim built at `runtime/host_shims/gemini/` (wrapper + response_guard); `"gemini"` added to `VALID_HOSTS` in `host_validation.py`; gemini branch added to `_load_runtime_handler()` in `innerlight_bootstrap.py`; registry promoted from `registry_only` to `partial` with capabilities `{host_wrapper, response_guard}`; verified live — `/runtime` returns `model_host: gemini` / `adapter: generic+gemini`, `/debug` executed, `/verify` confirmed with execution proof written.
- **priority:** P2
- **signal:** implementation
- **owner:** Engineering
- **goal:**
  - Move Gemini from `registry_only` to live runtime provider support
- **context:**
  - Gemini is a viable runtime-class provider and a real candidate for completing the remaining Provider Layer runtime gap
  - Blocked on WQ-024 completing denominator definition first
- **scope:**
  - Add Gemini host shim / wrapper
  - Wire bootstrap / provider selection path
  - Update `registry.py` tier/capabilities to match actual live support
  - Verify `/runtime`, `/debug`, `/verify`
  - Confirm capability gate behavior on supported turns
- **inputs:**
  - `runtime/providers/registry.py`
  - `runtime/providers/policy.py`
  - `runtime/providers/capability_gate.py`
  - Bootstrap / host shim loading path
  - Existing Claude / GPT / Grok shim patterns
- **success_criteria:**
  - Gemini resolves without fallback on a live runtime path
  - `/runtime` reports correct `model_host` and adapter
  - `/debug` and `/verify` succeed
  - Capability gate allows supported turns and blocks unsupported ones explicitly
  - Registry tier/capabilities match proven runtime behavior
- **constraints:**
  - Do not mark Gemini `implemented` until runtime path is live and verified
  - Do not weaken provider gate rules
  - Preserve existing Claude / GPT / Grok behavior
  - Explicit rejection required if Gemini path is incomplete

## WQ-023 — Llama provider runtime support

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Llama host shim built at `runtime/host_shims/llama/` (wrapper + response_guard); `"llama"` added to `VALID_HOSTS` in `host_validation.py`; llama branch added to `_load_runtime_handler()` in `innerlight_bootstrap.py`; Llama registered in `registry.py` and promoted from `registry_only` to `partial` with capabilities `{host_wrapper, response_guard}`; sovereign/local provider — no model connection in shim, command surface only; verified live — `/runtime` returns `model_host: llama` / `adapter: generic+llama`, `/debug` executed, `/verify` confirmed with execution proof written.
- **priority:** P2
- **signal:** implementation
- **owner:** Engineering
- **goal:**
  - Add Llama as a governed runtime-class provider
- **context:**
  - Llama is the strongest sovereign/self-hosted provider candidate and fits InnerLight's provider model better than constrained external products
  - Blocked on WQ-024 completing denominator definition first
- **scope:**
  - Add Llama provider record in registry
  - Implement local/self-hosted shim path
  - Wire bootstrap / provider selection path
  - Define tier/capabilities based on actual supported runtime surface
  - Verify `/runtime`, `/debug`, `/verify`
  - Confirm provider gate compatibility
- **inputs:**
  - `runtime/providers/registry.py`
  - Bootstrap / host shim loading path
  - Local model runtime choice (e.g. Ollama-backed or equivalent)
  - Existing provider shim patterns
- **success_criteria:**
  - Llama resolves as a real runtime provider
  - `/runtime` shows correct provider identity
  - `/debug` and `/verify` run successfully on supported path
  - Registry tier/capabilities match actual implementation
  - Provider gate enforces Llama capability boundaries correctly
- **constraints:**
  - Do not fake parity with hosted providers if Llama surface is smaller
  - Capabilities must reflect actual working support
  - Preserve existing host behavior
  - Explicit block required where Llama is not ready

## WQ-020 — Wire bounded_query() into memory injection path

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Replaced `_mem_read_all(n=20)` with `_mem_bounded_query()` (from `memory_access.bounded_query`) at both callsites — `_handle_general_conversation()` in `host_router.py` and `_render_memory()` in `runtime_entrypoint_wired.py`; direct `read_all` import removed from both files; verified live — `/memory` returns 26 events through governed Tier 2 path with no errors
- **owner:** Engineering
- **goal:**
  - Replace direct `_mem_read_all()` calls in the injection path with `bounded_query()` from `memory_access`, so the Tier 2 cap and governed access layer are actually enforced at runtime
- **context:**
  - `memory_access.bounded_query()` is fully implemented with a hard Tier 2 cap (20 events) and declared authority against `canonical/schemas/memory_tier_definitions.md`
  - `_handle_general_conversation()` in `host_router.py` calls `_mem_read_all(n=20)` directly from `memory_store`, bypassing the governed layer entirely
  - `_render_memory()` in `runtime_entrypoint_wired.py` also calls `_mem_read_all(n=20)` directly
  - Zero callsites exist for `bounded_query()` — the access control layer has never been invoked
- **tasks:**
  - Replace `_mem_read_all(n=20)` in `_handle_general_conversation()` with `bounded_query()` from `memory_access`
  - Replace `_mem_read_all(n=20)` in `_render_memory()` with `bounded_query()`
  - Remove or narrow the direct `memory_store` import in `host_router.py` if `read_all` is no longer needed there
- **files_to_modify:**
  - `runtime/router/host_router.py` (injection path)
  - `runtime/entry/runtime_entrypoint_wired.py` (`_render_memory`)
- **success_criteria:**
  - `bounded_query()` is the sole retrieval path for injection and `/memory` display
  - Direct `_mem_read_all()` calls are removed from both injection and display paths
  - Tier 2 cap is enforced through `memory_access`, not hardcoded at the callsite
  - Verified via `/memory` live MCP call returning events through the governed layer
- **constraints:**
  - Do not modify `memory_access.py`, `memory_retrieval.py`, or `memory_store.py`
  - Do not change the Tier 2 cap value
  - Do not alter the injection block format or context block rendering
  - Scope to callsite wiring only — no new commands, no new enforcement logic

## WQ-021 — Expose dimension-filtered retrieval via /memory command

- **date:** 2026-03-30
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Extended `_render_memory()` in `runtime_entrypoint_wired.py` to accept `args_text`; added `_parse_memory_filters()` to extract `who`/`where`/`how` tokens; when filters present, calls `memory_retrieval.query()` with parsed dimensions; when no args, preserves `bounded_query()` path; added `/memory` to `_ARGS_PERMITTED` in `host_router.py` so trailing args are not rejected; moved `/memory` to prefix-allowed in MCP allowlist; verified live — `/memory who:Router` executes with filter applied, returns `events: none` (no Router-tagged events in store, correct behavior)
- **owner:** Engineering
- **goal:**
  - Wire `memory_retrieval.query()` into the `/memory` command so the who/where/how/when filter dimensions are actually usable from a command surface, making retrieval inspectable without reading raw store files
- **context:**
  - `memory_retrieval.query()` supports four filter dimensions: `who` (agent name), `where` (substring), `how` (substring), `when_from`/`when_to` (ISO 8601 range)
  - No callsite exists for `memory_retrieval.query()` — the filter layer has never been invoked from any command or MCP surface
  - `/memory` currently renders the 20 most recent events with no filter support
  - The MCP `memory_status` tool wraps `/memory` and inherits the same limitation
- **tasks:**
  - Extend `/memory` argument parsing to accept optional filter tokens (e.g. `who:<name>`, `where:<value>`, `how:<value>`)
  - When filter args are present, call `memory_retrieval.query()` with the parsed dimensions instead of `bounded_query()`
  - When no args are present, preserve current behavior (bounded 20-event display)
  - Update `_render_memory()` to render filtered results with a filter summary header
- **files_to_modify:**
  - `runtime/entry/runtime_entrypoint_wired.py` (`_render_memory`, argument parsing)
- **success_criteria:**
  - `/memory who:Router` returns only events where Router is in the who list
  - `/memory where:mcp` returns only events with mcp in the where field
  - Unfiltered `/memory` behavior is unchanged
  - `memory_retrieval.query()` is the callsite for filtered queries
  - Verified via live MCP call with at least one filter dimension
- **constraints:**
  - Do not modify `memory_retrieval.py` or `memory_access.py`
  - Do not add a new slash command — extend `/memory` only
  - Do not expose `memory_retrieval.query()` directly from injection paths (injection uses `bounded_query()` only, per WQ-020)
  - Filter parsing must be additive — no breaking change to unfiltered `/memory`

## WQ-001 — Investigate `/runtime` Output Divergence Across Environments

- **date:** 2026-03-29
- **status:** closed
- **closed_date:** 2026-03-29
- **root_cause:** wrapper behavior — caller surfaces invoking MCP tools without explicit host parameter; now enforced at generic adapter layer via host_required_for_mcp gate
- **goal:**
  - Determine why `/runtime` appears to differ across Claude and GPT environments even when `/debug` shows identical core runtime state
- **success_criteria:**
  - Confirm whether compared Claude and GPT runs were on the same build/revision
  - Compare `/runtime` formatter/render path across both environments
  - Verify whether either client wrapper enriches, truncates, or remaps `/runtime` output
  - Confirm whether header/banner text can resolve from an internal handler name instead of the public command name in any branch
  - Run `/verify` across both environments and determine whether divergence is isolated to `/runtime` presentation
  - Produce a final root-cause conclusion categorized as one of: formatter divergence, wrapper behavior, build mismatch, or other confirmed cause
- **constraints:**
  - Do not assume GPT-only host resolution failure without evidence
  - Treat matching `/debug` output as current source-of-truth for core runtime parity
  - Do not diagnose host identity resolution as root cause unless supported by direct output
  - Scope investigation to presentation/rendering, wrapper behavior, and version/build parity unless new evidence appears

## WQ-002 — Add per-call host propagation to MCP runtime tools

- **date:** 2026-03-29
- **source:** live_runtime_gap
- **status:** closed
- **closed_date:** 2026-03-29
- **resolution:** host parameter present and enforced across all three MCP tools; no-host behavior updated to hard block (host_validation_failed); Grok shim wiring fixed (normal_conversation_handler made optional) — all three hosts verified live
- **owner:** Architecture / MCP Integration
- **goal:**
  - Ensure InnerLight host identity is resolved consistently per request across all MCP invocation surfaces by passing an explicit host signal on each call, rather than relying on process-scoped environment state or context-dependent fallback behavior
- **tasks:**
  - Audit MCP tool entrypoints to identify where host identity is currently omitted
  - Add optional `host` parameter to runtime-executing MCP tools: `runtime_status`, `verify_runtime`, `debug_runtime`, and any client-executing tool such as `/client`
  - Validate allowed host values: `claude`, `gpt`, `grok`
  - Pass the selected host through to bootstrap as explicit `--host <value>`
  - Preserve truthful behavior when no host is passed: block with `host_validation_failed`, do not silently collapse to Claude or GPT
  - Verify runtime output remains transparent and accurate for the current call: `model_host`, `adapter`, snapshot blocks
  - Confirm host identity resolves consistently across different caller surfaces using the same MCP server process
  - Document the enforcement rule explicitly: omitting `host` is a hard block, not a fallback
- **files_to_review:**
  - `innerlight_mcp.py`
  - `innerlight_bootstrap.py`
  - `runtime/entry/runtime_entrypoint_wired.py`
  - `runtime/router/host_router.py`
  - Any MCP tool registration surface that invokes runtime commands
- **success_criteria:**
  - The same MCP server process can truthfully serve Claude, GPT, and neutral calls without sticky host bleed
  - `/runtime` reports `model_host: claude` and `adapter: generic+claude` when called with `host=claude`
  - `/runtime` reports `model_host: gpt` and `adapter: generic+gpt` when called with `host=gpt`
  - All tools return `status: blocked` + `reason: host_validation_failed` when no host is passed — silent fallback to any host identity is not permitted
  - `/verify`, `/debug`, and client-executing calls follow the same host-resolution behavior
  - No caller surface depends on inherited process env alone for correct host identity
- **constraints:**
  - No command registry changes
  - No new public slash commands
  - Preserve locked shared-runtime vs host-layer truth model
  - Do not infer host from assistant identity unless that signal is explicitly available in the request path
  - No silent default to Claude or GPT when host is absent

## WQ-019 — Wire ClosureGate into post-turn execution flow

- **date:** 2026-03-29
- **status:** closed
- **closed_date:** 2026-03-29
- **resolution:** ClosureGate wired into `handle_user_turn_structured()` in `runtime_entrypoint_wired.py`; reads hook record via `VerificationResultConsumer.get_post_turn(turn_id)`, evaluates gate, writes `closure_verdict_{turn_id}.json` to `STATE_ROOT/hooks/`; fully non-blocking (bare try/except); verified live — two consecutive turns produced `eligible: true`, `basis: queue_rules.md Section 3`, `gap: null`
- **owner:** Engineering
- **goal:**
  - Call `ClosureGate.evaluate()` automatically after post-turn evidence is written, and record the verdict in a machine-readable surface for downstream inspection
- **context:**
  - `ClosureGate` is fully implemented in `runtime/entry/closure_gate.py` with three gates (evidence present, verifier called, verdict ok) plus Section 8 cross-env path
  - `fire_post_turn_hook()` writes hook records with verifier evidence after every command turn
  - `VerificationResultConsumer` reads those records back as `HookResult`
  - Currently `ClosureGate` has zero callsites — it is never invoked automatically
- **tasks:**
  - Locate `VerificationResultConsumer` and confirm it can read the hook record written by `fire_post_turn_hook()` for the same `turn_id`
  - After `fire_post_turn_hook()` completes in `runtime_entrypoint_wired.py`, call `VerificationResultConsumer.get_post_turn(turn_id)` and pass the result to `ClosureGate.evaluate()`
  - Write the `ClosureVerdict` to a machine-readable record (alongside or within the existing hook file, or as a separate verdict file)
  - Ensure errors in gate evaluation are caught and do not propagate to the turn result
- **files_to_modify:**
  - `runtime/entry/runtime_entrypoint_wired.py` (primary — add gate call post-turn)
  - `runtime/entry/closure_gate.py` (read-only reference)
  - `runtime/entry/verification_result_consumer.py` (read-only reference)
- **success_criteria:**
  - After every command turn, a `ClosureVerdict` is produced and written automatically
  - `eligible: true` verdicts are recorded when verifier passes
  - `eligible: false` verdicts carry an explicit `gap` field
  - Gate evaluation failure does not block or alter the turn result
  - No manual invocation required
- **constraints:**
  - Do not modify `ClosureGate` logic
  - Do not block turn execution on gate failure
  - Do not alter existing hook record format
  - Scope to post-turn wiring only — no new commands, no new public surfaces

## WQ-018 — Surface provider capability gate in runtime/debug output

- **date:** 2026-03-29
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** `provider_capability_gate` written to `runtime_health_state` in `_route_conversation()` (host_router.py); pre-initialized in `_runtime_health_defaults()` so field is present from startup; rendered in both `/runtime` (single line) and `/debug` (section with allowed/tier/reason); verified live — `/runtime` returns `provider_capability_gate: True`
- **owner:** Engineering
- **goal:**
  - Expose `mediation_summary.capability_gate` on a runtime-visible audit surface so provider enforcement is inspectable via MCP commands without reading hook files
- **context:**
  - `capability_gate` result is populated per turn in `mediation_summary` (host_router.py lines 372–375) and flows into `RouteResult.payload`
  - It is correctly enforced — blocks with `provider_capability_gate` when a provider lacks a required capability
  - It is NOT currently surfaced in `/runtime` or `/debug` output — only reachable in hook JSON files
  - Making it visible completes the audit surface for provider enforcement
- **tasks:**
  - Identify where `runtime_health_state` is assembled for `/runtime` and `/debug` output
  - Add a `provider_capability_gate` field to the runtime health state that captures the last evaluated gate result (allowed/blocked, tier, reason if blocked)
  - Update it on each mediated turn from `mediation_summary["capability_gate"]`
  - Verify the field appears in `/runtime` and `/debug` output via live MCP calls
- **files_to_modify:**
  - `runtime/router/host_router.py` (write gate result to health state)
  - `runtime/entry/runtime_entrypoint_wired.py` (verify health state flows to output)
- **success_criteria:**
  - `/runtime` or `/debug` output includes a `provider_capability_gate` field after any mediated turn
  - Field shows `allowed: true` for passing turns and `allowed: false` + `reason` for blocked turns
  - No change to gate enforcement logic — surfacing only
  - Verified via live MCP call on at least one host
- **constraints:**
  - Do not modify `CapabilityGate` or `capability_gate.py`
  - Do not alter policy.py turn class mappings
  - Surfacing only — no new enforcement behavior
  - No new public slash commands

## WQ-027 — Raw Write Layer

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-30
- **resolution:** Raw write layer implemented at `memory_core/` (6 files: `__init__`, `types`, `schema`, `pathing`, `immutability`, `writer`). Partition path resolver produces `raw/users/{user_id}/{YYYY-MM}/{session_id}.jsonl`. Canonical event envelope validator enforces all memory_event fields plus routing fields. Append-only JSONL writer returns `WriteResult` with byte offset and sequence. Monotonic sequence assigned inside threading lock with fcntl cross-process lock. Immutability gate blocks delete, overwrite, truncate, and patch. `index_status` is informational only. Verified live — sequence starts at 0, increments without gaps, concurrent writes preserve integrity, partial write surfaced as `RawWriteError`. No existing runtime files modified. QA: PASS. RTK: truth_cleared.
- **priority:** P1
- **owner:** Engineering
- **goal:**
  - Establish an append-only raw event write layer where durable JSONL append is the only definition of write success.
- **tasks:**
  - Implement partition path resolver (`raw/users/{user_id}/{YYYY-MM}/{session_id}.jsonl`)
  - Implement canonical event envelope validator
  - Implement append-only JSONL writer with byte offset return
  - Enforce monotonic per-session sequence inside lock
  - Implement session-scoped file locking for concurrent writes
  - Implement immutability gate (no rewrite, no delete, no patch APIs)
  - Define and return `WriteResult` contract (with informational `index_status`)
- **files_to_review:**
  - `memory_core/pathing.py`
  - `memory_core/schema.py`
  - `memory_core/writer.py`
  - `memory_core/immutability.py`
  - `memory_core/types.py`
- **success_criteria:**
  - Events append correctly as one JSON line per event
  - Sequence starts at 0 and increments without gaps or duplicates
  - Concurrent writes are serialized and preserve sequence integrity
  - Partial write failures are surfaced and never repaired in place
  - No API path allows rewriting raw files
- **constraints:**
  - Raw append is the only durability boundary
  - Raw files are append-only or not touched at all
  - `index_status` is informational only
  - Sequence assignment occurs inside lock
  - No silent repair of corrupted or partial writes

## WQ-028 — Raw Event Index

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** Already satisfied at scheduler intake. `memory_core/indexer.py` fully implements `index_event()` (synchronous after append, informational — never propagates failure), `rebuild_index()` (deletes and rebuilds from raw JSONL), and `locate_event()` (file_path + byte_offset lookup by event_id). `memory_core/schema.sql` defines `raw_event_index` with all required columns (event_id, session_id, user_id, timestamp, sequence, file_path, byte_offset) and indexes on session, user, timestamp, and session+sequence composite. All success criteria met. No implementation triggered. Closed by Product Steward via scheduler run 2026-03-31.
- **priority:** P1
- **owner:** Engineering
- **goal:**
  - Enable fast lookup of raw events via a rebuildable SQLite index without changing write success semantics.
- **tasks:**
  - Create SQLite `raw_event_index` schema
  - Implement index writer (initially synchronous after append)
  - Store `file_path` and `byte_offset` for each event
  - Support indexing by `event_id`, `session_id`, `user_id`, `timestamp`
  - Implement full index rebuild from raw JSONL
- **files_to_review:**
  - `memory_core/indexer.py`
  - `memory_core/schema.sql`
  - `memory_core/writer.py`
- **success_criteria:**
  - Any event can be located without scanning JSONL files
  - Index can be deleted and fully rebuilt from raw
  - Index updates do not affect raw write success
  - Byte offsets resolve to correct event positions
- **constraints:**
  - Index is derived, never a source of truth
  - Raw write success cannot depend on index state
  - Index must be fully rebuildable from raw
  - No dual-write success coupling (raw + index)

## WQ-029 — Read Path and Session Reconstruction

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** `memory_core/reader.py` implemented with full read pipeline (index → file → byte offset → decode). `read_event()` locates by event_id via index, reads raw record, raises `CorruptionError` on event_id mismatch or bad JSON, raises `RawReadError` on missing/unreadable file, raises `KeyError` when not indexed. `read_session()` reconstructs full session ordered by sequence ASC, surfaces sequence gaps, session_id mismatches, sequence mismatches, and parse failures in `SessionReconstructionResult.corruption_details` — never silently drops them. `RawReadError` propagates (infrastructure failure). Index used as locator only; raw JSONL is source of truth. No raw mutation. No derived layer. Verified end-to-end via writer → index_event → read_session (3 events, seq 0-2, no corruption) and read_event (all event_ids resolved). QA: PASS. RTK: truth_cleared.
- **priority:** P1
- **owner:** Engineering
- **goal:**
  - Enable deterministic reconstruction of sessions from raw events using the index.
- **tasks:**
  - Implement read pipeline: index → file → byte offset → decode
  - Build session reconstruction ordered by sequence
  - Implement corruption detection during read
  - Surface corruption explicitly (no silent handling)
- **files_to_review:**
  - `memory_core/reader.py`
  - `memory_core/indexer.py`
- **success_criteria:**
  - Full session replay works from raw only
  - Events are returned in correct sequence order
  - Corrupted sessions are detected and surfaced
  - No derived layer required for reconstruction
- **constraints:**
  - Read path must not mutate raw
  - Index is used only as locator, not authority
  - Corruption is surfaced, never repaired in read path

## WQ-030 — Summary Projection (Eager)

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** Already satisfied at scheduler intake. `memory_core/projections/summary.py` fully implements `on_session_close()` (eager trigger on session close, reads raw events via index, generates deterministic JSON summary with `sort_keys=True`, writes to derived store), `rebuild_summary()` (deletes existing projection and re-triggers from raw — identical content_hash guaranteed by deterministic generation), and `_generate_summary_content()` (deterministic serialization). `memory_core/derived_store.py` implements `derived_projections` SQLite table with all required columns (`projection_id`, `session_id`, `user_id`, `projection_type`, `content`, `derived_from`, `content_hash`, `rebuild_policy`, `version`, `created_at`), `write_projection()` (INSERT OR REPLACE with `derived_from` as JSON array of raw event_ids, `rebuild_policy = "eager"`, versioned), `delete_session_projections()`, and `read_session_projections()`. All success criteria met. No implementation triggered. Closed by Product Steward via scheduler run 2026-03-31.
- **priority:** P2
- **owner:** Engineering
- **goal:**
  - Introduce the first derived projection (session summary) with eager rebuild on session close.
- **tasks:**
  - Create `derived_projections` table
  - Implement summary generator from raw events
  - Trigger summary creation on `session_close`
  - Store `derived_from` event_ids and `content_hash`
  - Set `rebuild_policy = eager`
- **files_to_review:**
  - `memory_core/projections/summary.py`
  - `memory_core/derived_store.py`
- **success_criteria:**
  - Summary is generated automatically on session close
  - Projection links back to raw event_ids
  - Deleting derived data and rebuilding produces identical results
  - Summary is marked rebuildable and versioned
- **constraints:**
  - Derived data must always be rebuildable from raw
  - No derived data is written back into raw
  - Summary must include `derived_from` linkage
  - Rebuild policy must be explicitly stored

## WQ-031 — Staleness and Rebuild System

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** Already satisfied at scheduler intake. `memory_core/staleness.py` fully implements staleness_log table (fresh/stale/rebuilding/failed states), staleness detection via check_staleness() (new_events, version_bump, hash_mismatch), state transitions (mark_stale, mark_rebuilding, mark_fresh, mark_failed, register_fresh), and get_status() for read-time surfacing. `memory_core/rebuilder.py` fully implements handle_staleness() with eager/lazy/warn_stale policy enforcement and rebuild_now() with handler dispatch, state machine transitions, and explicit failure surfacing. Stale projections are never silently treated as fresh. Rebuild does not modify raw events. All success criteria met. Closed by Product Steward via scheduler run 2026-03-31.
- **priority:** P2
- **owner:** Engineering
- **goal:**
  - Ensure derived projections remain correct through explicit staleness tracking and rebuild logic.
- **tasks:**
  - Implement staleness detection (new events, version bump, hash mismatch)
  - Create `staleness_log` table
  - Implement rebuild states (fresh, stale, rebuilding, failed)
  - Implement eager and lazy rebuild mechanisms
  - Surface stale status on read
- **files_to_review:**
  - `memory_core/staleness.py`
  - `memory_core/rebuilder.py`
- **success_criteria:**
  - Projections are marked stale when inputs change
  - Rebuild updates projections deterministically
  - Stale projections are never silently treated as fresh
  - Rebuild failures are logged and surfaced
- **constraints:**
  - Stale projections must be visible to callers
  - Rebuild must not modify raw events
  - Rebuild must be deterministic given same inputs
  - Rebuild policy (`eager`, `lazy`, `warn_stale`) must be enforced

## WQ-032 — Causality Enforcement

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** `memory_core/causality.py` implemented with `emit_retrieval_use()` and `emit_derived_injection()` writing first-class raw events via `writer.append()`. `CausalityViolation` enforces hard failure on missing projection_id, empty derived_from, or boundary bypass via `require_causality()` guard. Causality payload includes `derived_from` event_id linkage for full causal chain reconstruction. No existing files modified. QA: PASS. RTK: truth_cleared.
- **priority:** P1
- **owner:** Engineering
- **goal:**
  - Ensure all use of derived knowledge is explicitly recorded via causality events.
- **tasks:**
  - Implement `retrieval_use` event emission
  - Implement `derived_injection` event emission
  - Enforce requirement: no derived usage without causality logging
  - Integrate causality events into raw write flow
- **files_to_review:**
  - `memory_core/causality.py`
  - `memory_core/writer.py`
- **success_criteria:**
  - Every derived retrieval produces a `retrieval_use` event
  - Every derived injection produces a `derived_injection` event
  - Missing causality logging results in hard failure
  - Full causal chain can be reconstructed from raw
- **constraints:**
  - Causality events are first-class raw events
  - No derived usage without logging
  - No silent bypass of causality system

## WQ-033 — Thread and Pattern Projections

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** `memory_core/projections/thread.py` implements cross-session thread grouping via `build_thread()` and `rebuild_thread()` — groups events by `thread_id` across sessions scoped to single user_id, uses synthetic `session_id="thread:{thread_id}"`. `memory_core/projections/pattern.py` implements behavior pattern signals via `build_patterns()` and `rebuild_patterns()` — detects recurring `what` field patterns with frequency and session spread, uses synthetic `session_id="patterns:{user_id}"`. Both use `rebuild_policy="lazy"`. Both registered in `rebuilder.py` `_get_rebuild_handler()`. Rebuild produces identical content_hash for both. No cross-user data leakage (queries scoped by `WHERE user_id = ?`). All projections link to raw event_ids via `derived_from`. QA: PASS. RTK: truth_cleared.
- **priority:** P2
- **owner:** Engineering
- **goal:**
  - Expand derived layer with multi-session reasoning via thread and pattern projections.
- **tasks:**
  - Implement thread projection (cross-session grouping)
  - Implement pattern_signal projection (behavior signals)
  - Apply `rebuild_policy = lazy` for both
  - Integrate with staleness and rebuild system
- **files_to_review:**
  - `memory_core/projections/thread.py`
  - `memory_core/projections/pattern.py`
- **success_criteria:**
  - Threads correctly span multiple sessions
  - Pattern signals are derived from event patterns
  - Lazy rebuild triggers correctly on read
  - Projections remain fully rebuildable
- **constraints:**
  - No cross-user data leakage
  - All projections must link to raw event_ids
  - Lazy rebuild must not serve incorrect data silently

## WQ-034 — Vector Layer

- **date:** 2026-03-30
- **source:** architecture_decision
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** `memory_core/vector_manifest.py` implements `vector_manifest` SQLite table with states (valid/invalidated/failed), `write_embedding()`, `invalidate_by_projection()`, `get_valid_embeddings()` (returns only state='valid'), `mark_failed()`, `delete_embedding()`. `memory_core/embedding_pipeline.py` implements `embed_projection()` (reads from derived_store only, never raw), `re_embed_projection()` (invalidate + fresh embed), `invalidate_and_re_embed()`, `embed_user_projections()` (batch with dedup). `CircularEmbeddingError` blocks embedding of retrieval_use/derived_injection types. `source_content_hash` links embeddings to projection state for invalidation detection. No existing files modified. QA: PASS. RTK: truth_cleared.
- **priority:** P3
- **owner:** Engineering
- **goal:**
  - Enable semantic recall via embeddings derived strictly from projections.
- **tasks:**
  - Implement `vector_manifest` table
  - Build embedding pipeline (from derived only)
  - Implement invalidation rules on rebuild
  - Implement re-embedding workflow
- **files_to_review:**
  - `memory_core/vector_manifest.py`
  - `memory_core/embedding_pipeline.py`
- **success_criteria:**
  - Embeddings are generated only from derived projections
  - Rebuild invalidates outdated embeddings
  - Re-embedding restores valid vector state
  - Retrieval never uses invalid embeddings
- **constraints:**
  - Raw events must never be embedded
  - Vector layer depends on derived stability
  - Invalid embeddings must not be used
  - No circular embedding of retrieval views

## WQ-035 — Semantic Projection Filter Rules

- **date:** 2026-03-31
- **source:** live_observation
- **status:** closed
- **closed_date:** 2026-03-31
- **resolution:** `memory_core/event_filter.py` implements classifier (not blacklist) with `classify_event()`, `is_semantic()`, `filter_events()`, `FILTER_VERSION="1.0.0"`. Positive criteria: semantic what-patterns, thread_id presence, semantic payload keys. Operational patterns: command execution markers, first-session markers, causality bookkeeping. Integrated into `summary.py` (returns semantic_event_count, operational_event_count, filter_version), `pattern.py` (returns total_events_analyzed=semantic only, operational_events_excluded), and `embedding_pipeline.py` (skips projections with empty derived_from). Version bumped to 2 in both projections. Raw fully preserved — all 5 test events intact after filtering. QA: PASS. RTK: truth_cleared.
- **priority:** P2
- **owner:** Engineering
- **goal:**
  - Define and implement projection-layer rules that exclude low-signal operational events from summary, pattern, and vector projections while preserving all events in raw.
- **context:**
  - First live run revealed that memory is currently dominated by operational verification events (`/verify executed`, `/runtime executed`, status checks). These are truthful but low-signal for semantic memory. The stack faithfully recorded and projected them — the weakness is upstream in event semantics, not in storage or projection infrastructure.
  - Current event stream mixes two classes: operational events (audit/monitoring value) and semantic events (context reuse / pattern detection value). Only the second class is useful for summary, pattern, and vector projections.
- **tasks:**
  - Define an explicit operational event filter: a versioned set of `what` field patterns that identify low-signal operational events
  - Implement filter application in summary projection (`on_session_close`) — exclude operational events from derived content and `derived_from`
  - Implement filter application in pattern projection (`build_patterns`) — exclude operational events from pattern detection
  - Implement filter application in embedding pipeline (`embed_user_projections`) — skip projections derived entirely from operational events
  - Expose filter rules as a named, importable constant (e.g. `OPERATIONAL_EVENT_PATTERNS`) so rules are auditable and versionable in one place
- **files_to_review:**
  - `memory_core/projections/summary.py`
  - `memory_core/projections/pattern.py`
  - `memory_core/embedding_pipeline.py`
  - new: `memory_core/event_filter.py` (filter rules + application logic)
- **success_criteria:**
  - Operational events remain fully recorded in raw (no deletion, no rewriting)
  - Summary projections exclude operational events from content and derived_from
  - Pattern projections skip operational events during detection
  - Filter rules are defined in one place, explicitly named, and importable
  - Rebuilding from the same raw inputs produces the same filtered result (determinism preserved)
- **constraints:**
  - No event is deleted, rewritten, or hidden from raw reconstruction
  - Exclusion happens only in derived/projection logic, never at write time
  - Filter rules must be explicit, versioned, and auditable — no implicit heuristics
  - Raw `total_events` count remains accurate (unfiltered)
  - Filtered event count must be surfaced separately so callers know filtering occurred

## WQ-056 — Fix Internal Context Leakage in Chat Response Path

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-01
- **renumbered_from:** WQ-053 (duplicate — WQ-053 already used by "Add send-time state integrity check")
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** product_observation
- **goal:**
  - Prevent internal prompt/context assembly from being returned or persisted as chat response content
- **success_criteria:**
  - `/chat` always returns a model-generated reply string, never the assembled prompt/enriched input
  - Unresolved or clarify signal paths do not return raw prompt/context blocks
  - Responses containing `[INNERLIGHT IDENTITY CONTEXT]`, `[INNERLIGHT SIGNAL CONTEXT]`, or `[INNERLIGHT MEMORY CONTEXT]` are rejected before return or persistence
  - Session history does not store leaked internal context
  - Product chat UI renders only final response content
- **constraints:**
  - Do not remove or weaken internal prompt assembly
  - Do not weaken SignalEngine or ConversationMediator
  - Fix response-boundary integrity at backend first
  - Add UI-side defensive rendering guard as secondary protection
  - Do not expose signal logic, archetype labels, memory context, or runtime mechanics in product chat
- **notes:**
  - Root cause is likely backend response contamination on unresolved-signal path — `/chat` returning assembled prompt as `response` value rather than model-generated output
  - UI protection should remain in place even after backend fix
  - Observed evidence: `dominant_signal: unresolved`, `response_type: clarify` visible in product chat surface alongside full `[INNERLIGHT IDENTITY CONTEXT]`, `[INNERLIGHT SIGNAL CONTEXT]`, `[INNERLIGHT MEMORY CONTEXT]` blocks

## WQ-057 — Dynamic Host Selection / Context-Switching Per Turn

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-01
- **signal:** structural_design
- **primary_owner:** Architect
- **source:** product_decision
- **goal:**
  - Design and implement per-turn model host selection so InnerLight can route individual turns to different generation backends (Claude, GPT) based on signal context, turn class, or other runtime criteria
- **success_criteria:**
  - Host selection logic is defined with explicit rules — no implicit heuristics
  - Authority boundaries are preserved: InnerLight runtime remains the reasoning authority; host selection changes only the generation backend
  - Selection rules are auditable and versionable in one place
  - Session consistency is maintained — no mid-session state corruption from host switching
  - Per-turn host selection does not introduce host-specific reasoning forks
  - Debug and reproducibility surfaces expose which host was used for each turn
- **constraints:**
  - Do not implement per-turn switching logic until architecture is defined
  - Do not add host-specific reasoning forks
  - Host selection rules must be explicit, named, and importable
  - Persistence and session schema must remain consistent regardless of host used
  - QA surface must account for multi-host turn sequences
- **notes:**
  - Prerequisite: WQ-055 (UI Shell) and WQ-056 (context leakage fix) must be closed — both are ✅
  - Current state: startup-selected host binding (WQ-057 predecessor) is implemented and truth-cleared
  - Do not begin implementation until Architect produces a structural handoff
  - Likely affects: `server/main.py`, `runtime/router/host_router.py`, session schema, provider policy layer


## WQ-058 — Audit Cue-Layer Substring Matching in `_read_signal()`

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** Confirmed: cue layer required boundary-aware logic. Two confirmed false positives: `"commit"` matching inside `"committee"` (decision cue fires with no decision context) and `"ship"` matching inside `"relationship"` (creation cue fires with no creation context). Double-fire on `"commitment"` also eliminated (`commit` + `commitment` both firing reduced to `commitment` only). Fix: `c in normalised` replaced with `re.search(r"\b" + re.escape(c) + r"\b", normalised)` at `runtime/signal/signal_engine.py` line ~501 — mirrors token-layer strategy exactly. `test_substring_audit.py` created with 12 cases covering full collision set + true-positive regression. 12/12 pass. All 5 signal types resolve correctly post-fix. QA: PASS. RTK: truth_cleared.
- **signal:** validation
- **primary_owner:** Engineering
- **source:** substrate_hardening
- **goal:**
  - Determine whether substring-based matching in the cue layer produces meaningful false positives, and validate whether cue matching should be boundary-aware, normalized, or left as-is
- **context:**
  - Token layer has been hardened with word-boundary matching
  - Cue layer still uses `if c in normalised` (substring containment)
  - Known example: `"commit"` matches inside `"commitment"`, accumulating enough score to reach the raw-score floor
  - This is the last remaining substrate-level ambiguity in `_read_signal()`
- **success_criteria:**
  - Identify all cue terms vulnerable to substring leakage
  - Run bounded test set with known collisions (commitment, committee, committed, relationship, pressured/pressure, exhausted/exhaustion, building/build, deciding/undecided)
  - Confirm one of: current cue behavior is acceptable OR cue matching requires boundary-aware logic
  - No regression in existing 27-scenario suite or charged-moment detection
- **constraints:**
  - Do not modify architecture
  - Do not modify scoring model
  - Adjust only cue matching behavior (if required)
  - Preserve deterministic behavior, raw-score floor, phrase-layer priority
- **files_to_review:**
  - `runtime/signal/signal_engine.py` — cue matching in `_read_signal()`

## WQ-059 — Freeze Canonical Signal Validation Suite

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** 4 canonical test suites created and truth-cleared. `test_charged_moment.py` (5 scenarios), `test_care_insight_boundary.py` (9 scenarios), `test_false_positive_audit.py` (18 scenarios), `test_substring_audit.py` (12 scenarios, pre-existing). Unified runner `run_signal_tests.py` created — all 44 tests pass via `python run_signal_tests.py`. `signal_engine.py` unchanged. QA: PASS. RTK: truth_cleared.
- **signal:** structural_design
- **primary_owner:** Engineering
- **source:** system_stabilization
- **goal:**
  - Establish a permanent regression suite for `_read_signal()` to prevent future drift and ensure all future changes are validated against known scenarios
- **context:**
  - Engine now passes: charged-moment entry validation (5), care/insight boundary (9), false-positive audit (18), token substring audit
  - These scenarios currently exist informally and must become a formal contract
- **success_criteria:**
  - Create canonical test suites: charged-moment (5), care vs insight boundary (9), false-positive audit (18), token/cue substring audit
  - All suites runnable in one command
  - Future `_read_signal()` changes must pass all suites before acceptance
- **constraints:**
  - No expansion of scope beyond current validated scenarios
  - No redesign of tests — only formalization
- **files_to_review:**
  - `test_care_insight_boundary.py` (existing)
  - `test_false_positive_audit.py` (existing)
  - `test_substring_audit.py` (existing)
  - New: unified test runner

## WQ-060 — Add Debug Trace Mode for `_read_signal()`

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** Already satisfied at scheduler check. `SignalDebugEntry` in `runtime/signal/signal_engine.py` captures all required fields: `token_matches`, `phrase_matches`, `cue_matches`, `bonus_matches`, `raw_score_pre_floor`, `dropped_by_floor`, `raw_score_final`. Gated by `debug=True` — never forwarded to response layer or user-facing output. `_debug_trace` only populated when `debug=True` is explicitly passed to `process()` or `_read_signal()`. All success criteria satisfied in current source-of-truth. Closed by Product Steward without implementation.
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** developer_tooling
- **goal:**
  - Expose internal signal-scoring behavior for development and validation without affecting runtime output
- **context:**
  - Current validation requires manual inference of why a signal won, what matched, and what was filtered
  - This slows iteration and increases ambiguity during debugging
- **success_criteria:**
  - Debug mode outputs: matched tokens, matched phrases, matched cues, bonus pairs triggered, raw scores per signal, candidates dropped by floor
  - Debug output only active in test/dev mode, never exposed in user-facing runtime
- **constraints:**
  - No impact to runtime performance or output
  - No changes to signal logic
- **files_to_review:**
  - `runtime/signal/signal_engine.py`

## WQ-061 — Validate Signal Conflict Resolution Across All Signal Pairs

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** All 5 untested adjacent signal pairs validated. boundary/care: clarify held correctly (2/2). creation/insight: clarify held on weak dominance (1/2), insight dominated correctly (1/2). boundary/decision: decision dominated cleanly (2/2). decision/creation: creation dominated cleanly (2/2). care/decision: care and decision each dominated once (2/2). No forced classification observed. Non-blocking note: "line being crossed" and "pulled toward them" did not register phrase matches — deferred to WQ-062. Truth-cleared by Runtime Truth Keeper.
- **signal:** validation
- **primary_owner:** Engineering
- **source:** system_validation
- **goal:**
  - Ensure correct behavior when multiple signal types are present or competing in the same input
- **context:**
  - Care vs insight boundary is stable
  - Remaining risk: other signal collisions not yet tested (boundary/decision, boundary/care, decision/creation, creation/insight, care/decision)
- **success_criteria:**
  - Test all adjacent signal pairs with mixed scenarios
  - For each pair: dominant signal resolves correctly OR clarify holds when dominance is weak
  - No forced classification under ambiguity
- **constraints:**
  - No architectural changes
  - Adjust only phrase patterns or cue weighting if necessary
  - Prerequisite: WQ-058 (cue-layer audit) should be closed first
- **notes:**
  - Suggested test inputs: "I need to respond to this but I don't trust my read", "I'm exhausted and also need to decide quickly", "I keep starting this but I'm not sure if it's even right", "Something is off and I think I need to say something"
- **files_to_review:**
  - `runtime/signal/signal_engine.py`

## WQ-062 — Expand Phrase-Pattern Coverage Across All Signals

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** 100 new phrase patterns added to _SIGNAL_PHRASES in runtime/signal/signal_engine.py — 20 per category (boundary: 36 total, decision: 36, creation: 33, care: 38, insight: 39 = 182 total). No duplicates within or across categories. Known gaps from WQ-061/WQ-064 addressed ("line being crossed", "i can't keep letting this slide", etc.). All 44 regression tests pass. 10/10 new-phrase spot checks resolve correctly. Scoring logic, token layer, cue layer, and bonus pairs unchanged. Truth-cleared by Runtime Truth Keeper.
- **signal:** implementation
- **primary_owner:** Engineering
- **source:** coverage_expansion
- **goal:**
  - Systematically expand phrase-level coverage for all five signal categories to improve real-world language handling
- **context:**
  - Current phrase layer was built reactively through validation
  - Needs proactive expansion to avoid future under-detection gaps
- **success_criteria:**
  - Add 20-30 phrase patterns per signal category (boundary, decision, creation, care, insight)
  - Cover direct, indirect, and emotionally charged phrasing
  - No duplication of existing patterns
  - No drift into generic or overly broad phrases
- **constraints:**
  - Maintain signal specificity
  - Preserve deterministic scoring
  - Must pass all existing regression suites (WQ-059) after expansion
  - Prerequisite: WQ-059 (frozen suite) and WQ-061 (conflict validation) should be closed first
- **files_to_review:**
  - `runtime/signal/signal_engine.py` — `_SIGNAL_PHRASES`

## WQ-063 — Promote `_read_signal()` as Canonical Signal Translation Layer

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** _read_signal() docstring updated in runtime/signal/signal_engine.py. Documents: role (candidate signal identification), scoring hierarchy (4 layers: tokens, phrases, cues, bonus pairs), candidate formation rule (raw_score ≥ 0.2 floor gate — corrected from prior inaccurate "non-zero" claim), clarify fallback conditions (both paths: no score at all, and all candidates dropped by floor gate), care/insight disambiguation rule, and single dominant signal rule alignment via module header. No behavioral changes. 44/44 regression tests pass. Truth-cleared by Runtime Truth Keeper.
- **signal:** structural_design
- **primary_owner:** Engineering
- **supporting_roles:**
  - Architect
- **source:** system_formalization
- **goal:**
  - Document `_read_signal()` as the official charged-moment signal translation layer within the InnerLight runtime
- **context:**
  - `_read_signal()` has evolved from simple token matching to: token layer (boundary-aware), phrase patterns, cue aggregation, bonus pairs, raw-score gating
  - This is now the true entry point for signal detection
- **success_criteria:**
  - Document: role of `_read_signal()`, scoring hierarchy, candidate formation rules, clarify fallback conditions
  - Align with canonical OS spec (single dominant signal rule)
  - Ensure future contributors understand this as intended design, not patchwork
- **constraints:**
  - No behavioral changes
  - Documentation only
- **files_to_review:**
  - `runtime/signal/signal_engine.py`

## WQ-064 — Validate Runtime Response Quality for Charged-Moment Entry

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** All 5 charged-moment signals validated. test_charged_moment.py: 5/5 pass. Signal context blocks confirmed: boundary→Protector, decision→Sovereign, creation→Weaver, care→Steward, insight→Mystic — all resolve type with structurally correct instructions covering accuracy, economy, direction, non-drift. Ambiguous case ("don't trust my read") resolves to decision — known phrase-coverage gap deferred to WQ-062, not a blocker. Pipeline structurally ready for product use. Truth-cleared by Runtime Truth Keeper.
- **signal:** validation
- **primary_owner:** Engineering
- **supporting_roles:**
  - QA
- **source:** product_validation
- **goal:**
  - Evaluate whether full system responses (not just signal classification) successfully guide users in charged moments
- **context:**
  - Signal engine is now validated at substrate, boundary, and false-positive levels
  - Product question remains: does the response actually land better than internal processing?
- **success_criteria:**
  - For charged-moment scenarios, responses meet: accuracy (signal feels correct), economy (concise, no over-explaining), direction (user knows what to do next), non-drift (no generic reflection or filler)
  - Reuse charged-moment scenarios across all five signals plus ambiguous inputs
- **constraints:**
  - No engine changes during this phase
  - Focus strictly on response structure, language, and experiment clarity
  - Prerequisite: WQ-058 through WQ-063 should be closed first
- **notes:**
  - This is the transition point from engine hardening to runtime/product validation
  - Confirmation that system output beats "staying in your head" is the success metric
- **files_to_review:**
  - Full signal pipeline output
  - Response construction layer

## WQ-065 — Define Admissibility Layer and Authority Model (System Spine)

- **date:** 2026-04-01
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** Admissibility layer defined by Architect. Topology: pre-routing gate + commit boundary gate wrapping _dispatch(). Evaluation timing: commit-time (discrete per turn). Inputs: signal_ctx, turn_class, app_state, continuation_verdict, pending_output_type. Inadmissible state taxonomy: pipeline bypass, context leakage, invalid continuation, unresolved signal with non-clarify response, authority violation. Authority model: single AdmissibilityGate owner, non-overridable, topologically isolated (wraps rather than is called by gated components). Integration points: pre-routing and commit boundary. Output serves as direct input to WQ-066. No implementation — architecture definition only.
- **signal:** structural_design
- **primary_owner:** Architect
- **source:** architectural_elevation
- **goal:**
  - Define where admissibility is computed, owned, and enforced in the InnerLight system, and establish it as a non-bypassable authority layer governing execution.
- **context:**
  - Current system supports: signal detection, runtime validation, blocked states, refusal paths
  - However: admissibility is not yet defined as a first-class system primitive; refusal is still behavioral (runtime outcome), not structural (topology constraint)
  - External architectural pressure (CARE model) highlights the need for: commit-level authority, non-realizable inadmissible states, boundary integrity under pressure, drift, and optimization
- **core_question:**
  - Where does the system determine whether a state is allowed to become real, and how is that authority made non-bypassable?
- **success_criteria:**
  - Define a dedicated admissibility layer in system architecture
  - Specify: when admissibility is evaluated (continuous vs commit-time), what inputs determine admissibility, what constitutes an inadmissible state
  - Define authority model: which component owns admissibility truth, whether it can be overridden (must be no), how it interacts with runtime, routing, and execution
  - Define integration points: pre-routing, pre-execution, commit boundary
- **constraints:**
  - No implementation in this ticket
  - No expansion into legal/policy modeling
  - Focus strictly on system architecture and authority definition
- **expected_outcome:**
  - Clear architectural placement of admissibility
  - Foundation for: non-bypassable execution boundary, structural refusal, non-realizability enforcement

## WQ-066 — Define Conditions for Non-Bypassable Enforcement at Execution Boundary

- **date:** 2026-04-02
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** Four structural enforcement conditions defined by Architect. (1) Gate monopoly on dispatch — _dispatch() reachable only through commit boundary gate. (2) Gate encompasses all forward-affecting state mutation — prior_signal, active_experiment, last_continuation_verdict must mutate inside gated region, not before it. (3) Gate is self-contained — does not share mutable input state with gated components. (4) Gate cannot be conditionalized — unconditional on every turn class. Shadow influence path identified and eliminated: current topology allows state mutation before gate, creating shadow influence via scoring boost and experiment continuation. Revised topology moves all forward-affecting mutations inside commit boundary gate. Enforcement invariant: gate must evaluate before any state mutation or dispatch on every turn. Failure modes catalogued (6). Behavioral blocking vs structural non-realizability clearly distinguished. No implementation — architecture definition only.
- **signal:** structural_design
- **primary_owner:** Architect
- **prerequisite:** WQ-065
- **source:** architectural_elevation
- **goal:**
  - Define the conditions under which enforcement at the execution boundary cannot be bypassed — under pressure, drift, optimization, or adversarial input.
- **context:**
  - WQ-065 defines what is allowed and where admissibility is owned
  - What remains undefined: what makes that enforcement structurally impossible to escape
  - Without this, governance is defined but not guaranteed — admissibility becomes a suggestion, not a constraint
- **core_question:**
  - What structural conditions must hold for an inadmissible state to be literally unrealizable and non-participatory — not merely blocked at runtime, but incapable of influencing routing, scoring, or realization pressure?
- **success_criteria:**
  - Inadmissible states have no alternate execution path
  - Inadmissible states cannot influence routing
  - Inadmissible states cannot influence scoring
  - Inadmissible states cannot apply realization pressure (no shadow path through influence)
  - Proof condition must show absence of both execution paths and shadow influence paths
  - Define the structural properties that make enforcement non-bypassable (e.g. topology, commit-gate placement, authority isolation, residual influence elimination)
  - Specify failure modes: what would need to break for bypass or shadow influence to become possible
  - Define the invariant that must hold at every execution boundary for enforcement to be trusted
  - Distinguish: runtime blocking (behavioral) vs structural non-realizability and non-participation (topological)
- **constraints:**
  - No implementation in this ticket
  - Depends on WQ-065 admissibility model being defined first
  - Focus strictly on enforcement guarantee conditions, not policy content
  - Non-participation must be treated as a first-class condition alongside non-execution
- **expected_outcome:**
  - Enforcement guarantee language that answers: "what makes this impossible to bypass and impossible to influence from"
  - Foundation for: residual influence elimination, drift resistance, trust boundary integrity under optimization pressure

## WQ-067 — Admissibility Gate Implementation

- **date:** 2026-04-02
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** End state already satisfied at time of queue processing. `runtime/admissibility/admissibility_gate.py` exists and is complete — both `evaluate_pre_routing()` and `evaluate_commit_boundary()` implemented with fail-closed behavior and WQ-066 structural conditions documented. Gate is wired unconditionally in `host_router.py` at pre-routing (line ~221) and all three `_dispatch()` commit boundary call sites (lines ~520, ~633, ~764). All WQ-067 success criteria confirmed present in current source-of-truth files. No implementation action required. Closed without further execution.
- **signal:** implementation
- **primary_owner:** Engineering
- **supporting_roles:**
  - Architect (advisory — WQ-065 and WQ-066 define the gate's architectural placement and invariants)
- **source:** enforcement_insertion
- **goal:**
  - Enforce admissibility as a required runtime evaluation step before any action execution
- **context:**
  - WQ-065 defined the admissibility layer (decision boundary, topology, authority model)
  - WQ-066 defined non-bypassable enforcement conditions (gate monopoly, mutation encapsulation, shadow influence elimination)
  - Commit-Bound Contract v0.2 formalizes the governing invariant
  - This ticket implements the gate that makes those definitions runtime-binding
- **specification:**
  - Insert an admissibility evaluation step between signal resolution and action dispatch
  - The gate must receive: resolved signal payload, execution intent
  - The gate must output: `admissible: true | false`, optional rejection reason
- **success_criteria:**
  - All execution attempts pass through admissibility gate
  - If `admissible = false`, execution is blocked
  - No execution path exists that skips this evaluation
  - Gate executes on every action path (no conditional invocation)
  - Gate is synchronous with execution flow (no deferred evaluation)
- **constraints:**
  - Must conform to architectural placement defined in WQ-065 (pre-routing gate + commit boundary gate wrapping `_dispatch()`)
  - Must enforce the four structural conditions from WQ-066 (gate monopoly, mutation encapsulation, self-containment, unconditional evaluation)
  - No conditional bypass paths
  - Fail closed on any evaluation failure
- **invariant_enforced:**
  - No action executes without passing admissibility evaluation
- **files_to_review:**
  - `runtime/signal/signal_engine.py`
  - `server/main.py`
  - `runtime/router/host_router.py`

## WQ-068 — Non-Bypassable Execution Choke Point

- **date:** 2026-04-02
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** End state already satisfied at time of queue processing. `runtime/router/host_router.py` `_dispatch()` (lines 1031–1070) is the single execution path for all model generation. `dispatch_cleared` one-shot token (defined in `app_state.py` line 163) is set exclusively after commit boundary gate pass at each of the three call sites (lines 544, 661, 1008) and consumed inside `_dispatch()` (line 1064). Fail-closed behavior confirmed: when `dispatch_cleared` is False, `router.dispatch_choke_blocked` is recorded and `""` returned immediately. No direct calls to `host_registry[...]` or `conversation_handler` exist outside `_dispatch()`. All WQ-068 success criteria confirmed present in current source-of-truth files. No implementation action required. Closed without further execution.
- **signal:** implementation
- **primary_owner:** Engineering
- **supporting_roles:**
  - Architect (advisory — WQ-066 defines the non-bypassability conditions this ticket implements)
- **source:** enforcement_insertion
- **goal:**
  - Ensure there is exactly one execution path, and it cannot bypass enforcement layers
- **context:**
  - WQ-066 defined four structural conditions for non-bypassable enforcement: gate monopoly on dispatch, gate encompasses all forward-affecting state mutation, gate is self-contained, gate cannot be conditionalized
  - This ticket implements the topological constraint that makes bypass structurally impossible
  - WQ-067 must exist before this ticket can fully wrap the enforcement path
- **specification:**
  - Refactor execution flow to route all actions through a single dispatch function/module
  - Remove or block any alternate execution entry points
  - Enforcement layers (admissibility + attestation) must sit inside this path
- **success_criteria:**
  - Static analysis shows a single entry point to execution
  - Attempted direct execution outside the choke point fails or is unreachable
  - Enforcement layers cannot be skipped under any code path
  - No direct calls to execution handlers outside the choke point
  - All agents/components use the same dispatch interface
- **constraints:**
  - Prerequisite: WQ-067 (admissibility gate) must be implemented first
  - Must preserve existing execution behavior for admissible states
  - No alternate entry points permitted
- **invariant_enforced:**
  - Execution has a single, non-bypassable path

## WQ-069 — Attestation Enforcement Binding

- **date:** 2026-04-02
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** Architect defined canonical/schemas/commit_attestation_schema_v0_1.md (5-field AttestationPayload, validation rules, issuance + consumption patterns) and canonical/schemas/commit_bound_contract_v0_2.md (sourced from uploaded PDF). Engineering implemented: AttestationPayload frozen dataclass in app_state.py; 3 new AppState fields (pending_attestation, last_consumed_attestation_sequence, attestation_sequence_counter); attestation issuance at all 3 commit boundary gate pass sites in host_router.py (before dispatch_cleared=True); attestation validation block inside _dispatch() (after dispatch_cleared check, before handler invocation); fail-closed on None, structural failure, wrong attester, block-reason, stale sequence. 20 explicit tests covering all block paths and valid-pass path. QA: PASS. Runtime Truth Keeper: truth_cleared_final_report.
- **signal:** implementation
- **primary_owner:** Engineering
- **supporting_roles:**
  - Architect (advisory — Commit-Bound Contract v0.2 and Attestation Schema v0.1 define the proof model)
- **source:** enforcement_insertion
- **goal:**
  - Bind execution permission to valid attestation per contract schema
- **context:**
  - Commit-Bound Contract v0.2 defines the governing invariant and admissibility conditions
  - Commit Attestation Schema v0.1 defines the proof fields and their contract mappings
  - WQ-067 implements the admissibility gate
  - WQ-068 ensures a single execution path
  - This ticket requires attestation as a binding condition on that path
- **specification:**
  - Require attestation payload on all execution requests
  - Validate attestation against Attestation Schema v0.1 and Commit-Bound Contract v0.2
  - Validation must include: structural validity (schema match), semantic validity (required fields present and consistent)
- **success_criteria:**
  - Execution without attestation is rejected
  - Invalid or malformed attestation blocks execution
  - Valid attestation permits execution (assuming admissibility passed)
  - No default or inferred attestation allowed
  - Validation is deterministic and fails closed
- **constraints:**
  - Prerequisite: WQ-067 (admissibility gate) and WQ-068 (choke point) must be implemented first
  - No default attestation — every execution must carry explicit proof
  - Validation must be deterministic
  - Fail closed on any validation failure
- **invariant_enforced:**
  - No execution occurs without valid attested truth

## WQ-070 — System-Wide Admissibility Closure Enforcement

- **date:** 2026-04-02
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** End state already satisfied at scheduler intake. AdmissibilityClosureGuard implemented in runtime/admissibility/admissibility_closure.py covering all 4 closure properties: (1) validate_state_transition — blocks forward-affecting mutations in inadmissible context; (2) neutralize_influence_on_block — zeros stale dispatch_cleared and pending_attestation tokens on gate block; (3) validate_temporal_composition — detects unconsumed tokens at multi-step flow boundaries; (4) validate_post_execution — confirms dispatch_cleared and pending_attestation consumed after _dispatch() returns. All 4 properties covered by explicit tests in test_admissibility_closure.py. Guard integrated in host_router.py at 14 call sites. Closed by Product Steward as already resolved — no implementation required.
- **signal:** implementation
- **primary_owner:** Engineering
- **supporting_roles:**
  - Architect (advisory — WQ-065, WQ-066, and Commit-Bound Contract v0.2 define the admissibility model this ticket extends to full lifecycle)
- **source:** invariant_extension
- **goal:**
  - Extend admissibility and non-participation from a boundary condition to a system-wide invariant, ensuring inadmissible states cannot be introduced, reconstructed, or exert influence anywhere in the system lifecycle
- **context:**
  - WQ-067 enforces admissibility at the execution boundary (entry condition)
  - WQ-068 ensures enforcement cannot be skipped (single path)
  - WQ-069 binds execution to validated truth (attestation)
  - These three enforce admissibility at the boundary. This ticket extends enforcement to the full lifecycle: internal state mutation, temporal composition, and indirect influence channels
  - Without this, boundary exclusion holds but inadmissible states can re-enter via internal mutation, multi-step composition, or indirect influence paths
- **specification:**
  - State transition enforcement: all state mutations must preserve admissibility. Any operation that produces an inadmissible state must be blocked or normalized to an admissible state
  - Influence path neutralization: inadmissible states must not affect routing decisions, scoring mechanisms, or prioritization/pressure signals. Any indirect influence channel must explicitly ignore or nullify inadmissible inputs
  - Temporal composition safety: sequences of individually admissible steps must not produce inadmissible outcomes. Multi-step flows must be validated for admissibility closure across transitions
  - Post-boundary enforcement: admissibility must be re-validated or guaranteed invariant after execution steps. No "trusted internal state" exemption allowed
- **success_criteria:**
  - No state mutation path produces an inadmissible state
  - No indirect system component (routing, scoring, etc.) is influenced by inadmissible inputs
  - Multi-step execution flows cannot compose into inadmissible outcomes
  - Inadmissible states are non-representable in persistent state, or immediately rejected/neutralized upon emergence
  - No silent degradation — inadmissible influence must be zeroed, not dampened
- **constraints:**
  - Prerequisite: WQ-067, WQ-068, and WQ-069 must be implemented first
  - Enforcement must apply globally, not limited to execution boundary
  - No reliance on detection after the fact — violations must be prevented, not corrected retroactively
  - No silent degradation
- **invariant_enforced:**
  - The system is closed under admissibility — no operation can produce, propagate, or be influenced by an inadmissible state


## WQ-071 — Admissibility Enforcement Coverage Proof

- **date:** 2026-04-02
- **status:** closed
- **closed_date:** 2026-04-02
- **resolution:** Coverage proof complete. Three deliverables produced and truth-cleared: `runtime/admissibility/coverage_map.md` (35 enumerated surfaces — 0 unguarded), `runtime/admissibility/proof_report.md` (8 enforcement layer proofs, all PASS), `runtime/admissibility/test_admissibility_coverage.py` (49 tests, 49 passed). All state mutation points, influence channels, and execution paths confirmed covered by admissibility enforcement. No unguarded path found. WQ-067/068/069/070 implementations untouched. QA and Runtime Truth Keeper both cleared.
- **signal:** validation
- **primary_owner:** Engineering
- **supporting_roles:**
  - Architect (advisory — WQ-065, WQ-066, WQ-070 define coverage surface)
- **source:** coverage_invariant
- **goal:**
  - Prove that all state mutation points, influence channels, and execution paths in the runtime are fully covered by admissibility enforcement, with no gaps or bypass routes
- **context:**
  - WQ-067 enforces the admissibility gate at the execution boundary
  - WQ-068 enforces the non-bypassable choke point
  - WQ-069 binds execution to validated truth via attestation
  - WQ-070 extends enforcement to the full lifecycle (state mutations, influence paths, composition, post-execution)
  - This ticket proves coverage is complete across all system surfaces — no unguarded path exists
- **specification:**
  - State mutation coverage audit: enumerate all state mutation points (explicit + implicit); verify each is gated by `validate_state_transition()` or structurally equivalent; identify any mutation occurring outside guarded paths
  - Influence path coverage audit: enumerate all components affecting routing, scoring, prioritization, and decision surfaces; verify inadmissible inputs are neutralized at each point
  - Execution path coverage audit: enumerate all execution entry points and dispatch routes; verify all paths pass through admissibility gate (WQ-067), non-bypassable choke point (WQ-068), and closure guard (WQ-070)
  - Side-channel detection: identify any indirect paths where state or influence can propagate (background processes, cached state, async flows); verify these are either guarded or structurally incapable of carrying inadmissible influence
- **deliverables:**
  - Coverage map: mutation points, influence channels, execution paths — with guard status at each
  - Proof report: explicit guard enforcement confirmed at every enumerated point
  - Test suite: tests validating no unguarded mutation, influence, or execution path exists
- **success_criteria:**
  - 100% of state mutation points are guarded or confirmed structurally incapable of producing inadmissible state
  - 100% of influence channels neutralize inadmissible inputs
  - 100% of execution paths pass through enforcement layers
  - No side-channel or indirect path can introduce or propagate inadmissible state
  - Coverage is documented (coverage map + proof report) and reproducible (test suite passes)
- **constraints:**
  - No assumptions — all coverage must be explicitly demonstrated from actual code paths, not intended architecture
  - No reliance on "intended architecture" — only actual code paths count
  - Must include both static analysis and runtime test validation
  - Fail if any unguarded path is discovered
  - Does not modify WQ-067, WQ-068, WQ-069, or WQ-070 implementations
- **invariant_proven:**
  - All system surfaces are covered by admissibility enforcement; no mutation, influence, or execution path exists outside the guard
