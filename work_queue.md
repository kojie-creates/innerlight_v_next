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
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   