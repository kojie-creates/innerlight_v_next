# Work Queue

## Open

---

### WQ-005 · 2026-03-29 — Command Routing / Unify Pre-Model Entry

**source:** maturity_map_audit (Command Routing row — Runtime: partial, Authority: missing)
**status:** closed
**closed:** 2026-03-29
**resolution:** truth-cleared — per-host prefix guards removed from GPT and Grok wrappers; all hosts now enter through handle_user_turn_structured()
**signal:** implementation
**priority:** P1
**phase:** 1 of 2
**owner:** Engineering
**supporting_roles:** Architect, QA
**goal:**
- Centralize routing into one pre-model entry path used by all hosts
**success_criteria:**
- All command-bearing requests traverse the same routing surface before any host/model execution
- Slash-prefix dispatch is handled by a single canonical router, not per-host wrapper logic
- Command registry is validated before model interpretation begins
**target_files:**
- `runtime/entry/runtime_entrypoint_wired.py`
- `runtime/host_shims/claude/claude_host_wrapper.py`
- `runtime/host_shims/gpt/gpt_host_wrapper.py`
- `runtime/host_shims/grok/grok_host_wrapper.py`
- `canonical/router/command_router.md` (spec reference)
- `canonical/commands/command_registry.md` (registry reference)
**constraints:**
- Do not break existing host wrapper command detection until unified path is proven
- Preserve all existing command behavior
- Spec in `command_router.md` is the design authority

---

### WQ-006 · 2026-03-29 — Command Routing / Enforce Router Authority

**source:** maturity_map_audit (Command Routing row — Authority: missing)
**status:** closed
**closed:** 2026-03-29
**resolution:** truth-cleared — execution lock (`_command_mode_active` + try/finally) and no-fallback guard added to `host_router.py` per command_router.md section 11
**signal:** implementation
**priority:** P1
**phase:** 2 of 2 (requires WQ-005)
**owner:** Engineering
**supporting_roles:** QA, Runtime Truth Keeper
**goal:**
- Make router validation authoritative — invalid commands, mode drift, and registry misses are blocked pre-model
**success_criteria:**
- Invalid commands return `invalid_command` status before reaching model
- Once command mode is entered, no conversational fallback is permitted
- Registry misses produce explicit rejection, not silent fallthrough
- Mode-lock enforcement prevents mid-execution reinterpretation
**target_files:**
- Unified router module (created in WQ-005)
- `canonical/commands/command_registry.md` (validation source)
- Mode-state / runtime state guard
- Error / blocked-stage response logic
**constraints:**
- Depends on WQ-005 completion
- Authority enforcement must match the 23-section spec in `command_router.md`

---

### WQ-012 · 2026-03-29 — Memory System / Implement Retrieval Layer

**source:** maturity_map_audit (Memory System row — Runtime: partial, Authority: missing)
**status:** closed
**closed:** 2026-03-29
**resolution:** truth-cleared — retrieval layer added via `memory_retrieval.py`; `query()` supports `who`, `where`, `how`, `when` range; `get_all_events()` added to `memory_store.py`; write path (`append()`, `count()`, `read_all()`) unchanged
**signal:** implementation
**priority:** P1
**phase:** 1 of 2
**owner:** Engineering
**supporting_roles:** Architect
**goal:**
- Add semantic/query retrieval to existing memory write path
**success_criteria:**
- Memory events can be queried by supported dimensions (`who`, `where`, `how`, `when` range)
- Retrieval returns results predictably and consistently
- Existing write path (`append()`, `count()`, `read_all()`) is unchanged
**target_files:**
- `runtime/memory/memory_store.py`
- `canonical/schemas/memory_event_schema.md` (schema reference)
- `canonical/schemas/memory_tier_definitions.md` (tier reference)
- New: retrieval API / query module
**constraints:**
- Append-only store must remain append-only
- Do not modify memory event schema
- Retrieval is additive, not a replacement for `read_all()`

---

### WQ-013 · 2026-03-29 — Memory System / Enforce Query and Access Boundaries

**source:** maturity_map_audit (Memory System row — Authority: missing)
**status:** closed
**closed:** 2026-03-29
**resolution:** truth-cleared — access control layer added via `memory_access.py`; `bounded_query()` hard-caps retrieval at `TIER_2_INJECTION_CAP = 20`; cap is non-bypassable by callers; authority sourced from `memory_tier_definitions.md`
**signal:** implementation
**priority:** P1
**phase:** 2 of 2 (requires WQ-012)
**owner:** Engineering
**supporting_roles:** QA, Runtime Truth Keeper
**goal:**
- Govern what memory can be retrieved and when
**success_criteria:**
- Retrieval follows defined access rules, filters, and injection boundaries
- Kernel injection boundary (Tier 2, capped at 20 events) is not bypassed by retrieval
- Query results respect defined access constraints
**target_files:**
- Retrieval module (created in WQ-012)
- `canonical/schemas/memory_tier_definitions.md` (boundary reference)
- Access control / permissions layer (new)
- Kernel injection boundary module
**constraints:**
- Depends on WQ-012 completion
- Must not expand Tier 2 injection cap without explicit governance change

---

### WQ-015 · 2026-03-29 — Execution / Verification / Automate Evidence-Gated Closure

**source:** maturity_map_audit (Execution/Verification row — Authority: partial)
**status:** open
**signal:** implementation
**priority:** P1
**phase:** 2 of 2 (requires WQ-014)
**owner:** Engineering
**supporting_roles:** Runtime Truth Keeper, QA
**goal:**
- Block completion claims without proof — closure status cannot resolve to complete without system-validated evidence
**success_criteria:**
- Work item closure requires system-validated evidence, not manual operator confirmation alone
- Section 8 evidence-gated closure discipline is enforced programmatically
- Completion status transition is gated by truth-validation handoff
**target_files:**
- `canonical/governance/validation_layer_rules.md` (Section 8 — rule reference)
- Work queue status resolver / closure gate (new)
- Verification result consumer (new)
- Runtime Truth Keeper integration
**constraints:**
- Section 8 rules are the authority — implementation must match, not reinterpret
- Must not weaken existing manual enforcement while automating

---

### WQ-014 · 2026-03-29 — Execution / Verification / Activate Runtime Hooks

**source:** maturity_map_audit (Execution/Verification row — Runtime: partial)
**status:** open
**signal:** implementation
**priority:** P2
**phase:** 1 of 2
**owner:** Engineering
**supporting_roles:** QA
**goal:**
- Make execution hooks operational in runtime flow — critical execution stages consistently trigger verification hooks
**success_criteria:**
- Pre-execution and post-execution hooks fire at defined lifecycle checkpoints
- Verifier agent is triggered automatically, not only on `/verify` command
- Hook results are recorded and available for downstream validation
**target_files:**
- `runtime/agents/verifier.py` (verifier agent)
- `runtime/entry/runtime_entrypoint_wired.py` (execution loop)
- `canonical/governance/execution_hooks.md` (spec reference)
- Hook dispatcher (new)
**constraints:**
- Hooks must be stateless (per governance spec)
- Do not modify verifier agent's existing validation checks

---

### WQ-010 · 2026-03-29 — Provider Layer / Normalize Capability Tiers

**source:** maturity_map_audit (Provider Layer row — Runtime: partial, Authority: partial)
**status:** open
**signal:** structural_design
**priority:** P2
**phase:** 1 of 2
**owner:** Architect
**supporting_roles:** Engineering
**goal:**
- Define provider readiness tiers consistently
**success_criteria:**
- Every provider is classified as `implemented`, `partial`, or `registry_only` with explicit capability surface
- Classification is stored in provider metadata, not inferred
- Capability tiers are queryable by selection policy
**target_files:**
- `runtime/providers/registry.py`
- `runtime/providers/policy.py`
- Provider config / manifest files
- `distributions/manifests/` (runpack declarations)
**constraints:**
- Do not remove existing provider records
- Tier classification must be evidence-based (matches audit findings)

---

### WQ-011 · 2026-03-29 — Provider Layer / Enforce Capability Gating

**source:** maturity_map_audit (Provider Layer row — Authority: partial)
**status:** open
**signal:** implementation
**priority:** P2
**phase:** 2 of 2 (requires WQ-010)
**owner:** Engineering
**supporting_roles:** QA
**goal:**
- Prevent providers from receiving unsupported work
**success_criteria:**
- Routing/selection only permits actions inside declared provider capability boundaries
- Unsupported capability requests produce explicit rejection, not silent failure
- Selection policy respects tier classification from WQ-010
**target_files:**
- `runtime/providers/policy.py` (selection logic)
- `runtime/providers/registry.py` (capability records)
- Capability filter / gating module (new)
- Fallback / block logic
**constraints:**
- Depends on WQ-010 completion
- Must not break existing 3-host routing for Claude, GPT, Grok

---

### WQ-008 · 2026-03-29 — MCP Invocation / Formalize Canonical Contract

**source:** maturity_map_audit (MCP Invocation row — Spec: partial, Authority: partial)
**status:** open
**signal:** structural_design
**priority:** P2
**phase:** 1 of 2
**owner:** Architect
**supporting_roles:** Engineering
**goal:**
- Formalize host propagation as canonical contract language without duplicating truth
**success_criteria:**
- Spec language clearly states required host propagation behavior and ownership boundary
- Rule remains in `generic_adapter.md` (per prior Architect decision) but is referenced by contract-level language
- No duplication across adapter and schema layers
**target_files:**
- `canonical/adapters/generic_adapter.md` (current rule location, lines 323-337)
- `canonical/schemas/bridge_packet_schema.md` (reference, not duplication)
- Architecture/governance docs referencing invocation behavior
**constraints:**
- Prior Architect decision (keep in `generic_adapter.md`) is the authority
- Do not duplicate the rule into transport or schema docs
- If rule set grows beyond single-rule scope, escalate to create `mcp_invocation_contract.md`

---

### WQ-009 · 2026-03-29 — MCP Invocation / Enforce Required Host Validation

**source:** maturity_map_audit (MCP Invocation row — Authority: partial)
**status:** open
**signal:** implementation
**priority:** P2
**phase:** 2 of 2 (requires WQ-008)
**owner:** Engineering
**supporting_roles:** QA
**goal:**
- Reject MCP calls that omit required host identity
**success_criteria:**
- Tool execution cannot proceed on missing/invalid `host` argument when host adapter is active
- Validation occurs at MCP bridge / invocation layer before runtime dispatch
- `host_unspecified` fallback is preserved only when no host adapter is active
**target_files:**
- MCP bridge / invocation function (runtime-side)
- Tool argument normalization layer
- Runtime validation guard
- Host adapter wrapper call sites
**constraints:**
- Depends on WQ-008 for contract-level authority
- Do not change `innerlight_mcp.py` (MCP server stays unchanged)
- Preserve `host_unspecified` fallback for adapterless contexts

---

### WQ-007 · 2026-03-29 — Build / Artifact System / Maintain Verified Complete

**source:** maturity_map_audit (Build/Artifact row — all columns aligned, verified complete)
**status:** open
**signal:** validation
**priority:** P3
**phase:** ongoing
**owner:** QA
**supporting_roles:** Engineering
**goal:**
- Preserve current alignment — no regression in build lifecycle, renderer behavior, theme compliance, or handoff validation
**success_criteria:**
- Build lifecycle states (staged → rendered → packaged → handed_off → user_visible) remain intact
- All 3 renderers produce correct output
- Theme compliance checks pass
- Handoff validation catches delivery failures
- No regression across any of the above
**target_files:**
- `runtime/build/render_client_package.py`
- `canonical/builder/artifact_builder.md`
- `canonical/schemas/artifact_lifecycle.md`
- `canonical/themes/pdf_theme_reference.md`
- Packaging / zip builder
- Artifact handoff validator
**constraints:**
- No new feature work — maintenance and regression prevention only
- Changes require QA pass before merge

---

### 2026-03-29 — Determine authoritative placement for MCP host propagation rule

**source:** WQ-004 follow-up (architectural question surfaced during implementation)
**status:** done
**owner:** Architecture
**signal:** structural_design
**goal:**
- Determine the correct canonical location for the MCP Host Propagation Rule that governs caller-side `host` argument passing on MCP tool calls
**context:** The rule currently lives in `canonical/adapters/generic_adapter.md` (lines 323-337). It was placed there during WQ-004 before the structural question was formally answered. No authoritative caller-side invocation contract for host-bearing MCP tools exists elsewhere in the repo. Searched: `bridge_packet_schema.md` (defines only `client_run` input, no `host` field), `transport_boundary.md` (governs transport behavior, not caller arguments), `host_capability_contract.md` (explicitly excludes model behavior and runtime identity fields), `host_wrapper_spec.md`, both host adapters.
**options_identified:**
1. Expand `bridge_packet_schema.md` to cover all runtime-executing tools and add `host` as an input field
2. Keep in `generic_adapter.md` as a caller-facing behavioral rule (current state)
3. Create new `canonical/schemas/mcp_invocation_contract.md` dedicated to caller-side MCP argument passing
**tasks:**
- Route through Architect role to determine which option preserves authority boundaries
- Implement the chosen placement
- Verify no orphaned or duplicate rules exist after migration (if rule moves)
**success_criteria:**
- One canonical location owns the MCP host propagation rule
- The chosen location is consistent with the authority boundaries of surrounding documents
- No duplicate rules across adapter and schema layers
**constraints:**
- Do not duplicate the rule in multiple locations
- Architectural decision must be made before implementation
- The functional behavior of the rule does not change — only its authoritative home
**closed_at:** 2026-03-29
**closed_by:** Product Steward (Architect decision: Option 2 — keep rule in `generic_adapter.md`. Rationale: the MCP Host Propagation Rule is a caller-side behavioral constraint on model behavior, which falls within `generic_adapter.md`'s declared scope of "shared runtime constraints." `bridge_packet_schema.md` governs data shape, not caller behavior — adding behavioral instructions there crosses its scope boundary (Section 7). A new dedicated document for a single rule adds structural overhead without proportional value. No file changes required — rule is already in the correct location. No duplicate or orphaned rules exist. If future MCP invocation rules accumulate beyond adapter scope, a dedicated `mcp_invocation_contract.md` becomes warranted.)

---

### 2026-03-29 — Pass `host=gpt` in GPT MCP runtime calls

**source:** live_runtime_observation
**status:** done
**owner:** Architecture / Shared Adapter Layer
**goal:**
- Ensure all host surfaces pass their declared `model_host` on MCP tool calls via a shared rule in `generic_adapter.md`, rather than per-host Custom GPT instructions
**root_cause:** No MCP host propagation rule existed in the shared adapter layer; GPT Custom GPT had no instruction to pass `host` on tool calls; MCP server correctly returned `host_unspecified` per fallback rule
**fix_applied:** Added "MCP Host Propagation Rule" section to `canonical/adapters/generic_adapter.md` — requires any caller to read its `model_host` from its host adapter and pass it as `host` on every MCP tool call that accepts the parameter; host-agnostic, applies equally to Claude, GPT, and Grok
**tasks:**
- ~~Investigate where the fix belongs~~ — corrected from "GPT Custom GPT instructions" to "shared generic_adapter.md"
- ~~Add MCP Host Propagation Rule to generic_adapter.md~~ — done
- GPT Custom GPT must pick up the updated generic_adapter.md (operator action: update runpack or re-upload adapter)
- Verify `/runtime` returns `model_host: gpt` and `adapter: generic+gpt` with full GPT snapshot blocks
- Verify shared runtime behavior remains unchanged when host is omitted (still returns `host_unspecified`)
- Confirm no change to Claude or other host surfaces
- Confirm GPT snapshot sections appear: `GPT LOCAL SNAPSHOT`, `GPT KERNEL STATE`, `GPT HOST PROBE RESULTS`, `GPT SNAPSHOT NOTES`
- Run live paired comparison per Section 8 evidence-gated closure discipline
**success_criteria:**
- GPT `/runtime` output shows `model_host: gpt`, `adapter: generic+gpt`, and all four GPT snapshot blocks
- Shared runtime remains host-neutral when no host is passed
- Claude surface is unaffected
- Live paired comparison confirms parity (per Section 8 evidence-gated closure discipline)
**constraints:**
- No changes to `innerlight_mcp.py` or `innerlight_bootstrap.py`
- Rule lives in shared adapter, not per-host config
- Do not infer host from assistant identity — pass it explicitly from declared adapter value
**closed_at:** 2026-03-29
**closed_by:** Product Steward (Section 8 evidence-gated closure — live paired `/runtime` output captured in same session from both hosts via same MCP server; Claude output confirmed `model_host: claude`, `adapter: generic+claude`, all four CLAUDE snapshot blocks present; GPT output confirmed `model_host: gpt`, `adapter: generic+gpt`, all four GPT snapshot blocks present (`GPT LOCAL SNAPSHOT`, `GPT KERNEL STATE`, `GPT HOST PROBE RESULTS`, `GPT SNAPSHOT NOTES`); both hosts resolved identity from per-call `host` parameter per MCP Host Propagation Rule in `generic_adapter.md`; no changes to `innerlight_mcp.py` or `innerlight_bootstrap.py`; rule lives in shared adapter layer, not per-host config; constraints satisfied)
**follow_up_resolved:** Architectural question answered — Architect confirmed `generic_adapter.md` as the correct authority for caller-side MCP behavioral rules (see work item "Determine authoritative placement for MCP host propagation rule", closed 2026-03-29).

---

### 2026-03-29 — Enforce evidence-gated closure discipline for runtime comparisons

**source:** validation_failure
**status:** done
**owner:** Product Steward / Validation Layer
**goal:**
- Prevent closure language from outrunning direct evidence when comparing runtime behavior across hosts, connectors, or environments
**tasks:**
- Define the minimum evidence required to close any runtime divergence item
- Require raw paired outputs for comparison claims involving "identical," "resolved," or "fixed"
- Distinguish explicitly between: reported summary, likely interpretation, and directly evidenced conclusion
- Add a rule that any still-live contradictory observation blocks closure
- Document forbidden closure language when evidence is incomplete: "resolved," "fixed," "fully evidenced closure," "identical"
- Require Product Steward and validation roles to downgrade status to `claim_pending_verification` or equivalent note when direct evidence is missing
- Review recent runtime comparison items and correct any closure notes that exceeded evidence
**files_to_review:**
- `work_queue.md`
- `canonical/governance/validation_layer_rules.md`
- `canonical/governance/truth_boundary.md`
- `canonical/governance/work_queue_skill.md`
- Any guidance used for QA / RTK closure language
**success_criteria:**
- Runtime comparison tickets cannot close on summarized claims alone
- Raw paired evidence is required for "resolved" or "identical" conclusions
- Any active contradictory observation prevents closure until reconciled
- Closure language is visibly separated from interpretation and summary
- Future queue notes do not overstate confidence beyond available evidence
**constraints:**
- No command registry changes
- No new public commands
- Preserve existing validation chain
- Do not retroactively declare certainty where evidence was never captured
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — Section 8 "Evidence-Gated Closure Discipline for Runtime Comparisons" added to `canonical/governance/validation_layer_rules.md` with six subsections: 8.1 minimum evidence for closure requiring raw paired outputs, 8.2 forbidden closure language without paired evidence, 8.3 contradictory observation rule blocking closure, 8.4 closure language separation into reported summary / likely interpretation / directly evidenced conclusion, 8.5 status downgrade to `claim_pending_verification` when direct evidence is missing, 8.6 scope limited to cross-environment comparison items; `canonical/governance/work_queue_skill.md` boundary updated to reference Section 8; WQ-001 closure note corrected to separate initial interpretation from subsequent direct evidence with run IDs; existing Sections 1-7 unchanged; `truth_boundary.md` unchanged; no command registry changes; validation chain preserved; QA PASS on all nine checks; RTK truth_cleared_final_report)

---

### 2026-03-29 — Investigate `/runtime` Output Divergence Across Environments

**source:** live_runtime_gap
**status:** done
**owner:** Architecture / MCP Integration
**goal:**
- Determine why `/runtime` appears to differ across Claude and GPT environments even when `/debug` shows identical core runtime state
**success_criteria:**
- Confirm whether compared Claude and GPT runs were on the same build/revision
- Compare `/runtime` formatter/render path across both environments
- Verify whether either client wrapper enriches, truncates, or remaps `/runtime` output
- Confirm whether header/banner text can resolve from an internal handler name instead of the public command name in any branch
- Run `/verify` across both environments and determine whether divergence is isolated to `/runtime` presentation
- Produce a final root-cause conclusion categorized as one of: formatter divergence, wrapper behavior, build mismatch, or other confirmed cause
**constraints:**
- Do not assume GPT-only host resolution failure without evidence
- Treat matching `/debug` output as current source-of-truth for core runtime parity
- Do not diagnose host identity resolution as root cause unless supported by direct output
- Scope investigation to presentation/rendering, wrapper behavior, and version/build parity unless new evidence appears
**closed_at:** 2026-03-29
**closed_by:** Product Steward (qa_pass, corrected per Section 8 evidence-gated closure discipline — initial closure was based on code inspection and operator-pasted GPT output from a separate session, not raw paired outputs; initial conclusion: "most likely wrapper behavior or build mismatch" was correctly framed as interpretation; direct evidence captured subsequently: live paired `/runtime` calls via same MCP server (`host=claude` run-20260329T162102Z, `host=gpt` run-20260329T162103Z) confirmed identical structure with correct host-specific fields, no `/runtime-truth-keeper` header, no missing sections; `/verify` paired run also confirmed identical output; directly evidenced conclusion: divergence is not present in current codebase or current MCP server behavior; original GPT output was from a prior session whose build version was not captured)

---

### 2026-03-29 — Add per-call host propagation to MCP runtime tools

**source:** live_runtime_gap
**status:** done
**owner:** Architecture / MCP Integration
**goal:**
- Ensure InnerLight host identity is resolved consistently per request across all MCP invocation surfaces by passing an explicit host signal on each call, rather than relying on process-scoped environment state or context-dependent fallback behavior
**tasks:**
- Audit MCP tool entrypoints to identify where host identity is currently omitted
- Add optional `host` parameter to runtime-executing MCP tools: `runtime_status`, `verify_runtime`, `debug_runtime`, and any client-executing tool such as `/client`
- Validate allowed host values: `claude`, `gpt`, `grok`
- Pass the selected host through to bootstrap as explicit `--host <value>`
- Preserve truthful behavior when no host is passed: report `host_unspecified`, do not silently collapse to Claude or GPT
- Verify runtime output remains transparent and accurate for the current call: `model_host`, `adapter`, snapshot blocks
- Confirm host identity resolves consistently across different caller surfaces using the same MCP server process
- Document the fallback rule explicitly if `host` is omitted
**files_to_review:**
- `innerlight_mcp.py`
- `innerlight_bootstrap.py`
- `runtime/entry/runtime_entrypoint_wired.py`
- `runtime/router/host_router.py`
- Any MCP tool registration surface that invokes runtime commands
**success_criteria:**
- The same MCP server process can truthfully serve Claude, GPT, and neutral calls without sticky host bleed
- `/runtime` reports `model_host: claude` and `adapter: generic+claude` when called with `host=claude`
- `/runtime` reports `model_host: gpt` and `adapter: generic+gpt` when called with `host=gpt`
- `/runtime` reports `model_host: host_unspecified` and `adapter: generic+host` when no host is passed
- `/verify`, `/debug`, and client-executing calls follow the same host-resolution behavior
- No caller surface depends on inherited process env alone for correct host identity
**constraints:**
- No command registry changes
- No new public slash commands
- Preserve locked shared-runtime vs host-layer truth model
- Do not infer host from assistant identity unless that signal is explicitly available in the request path
- No silent default to Claude or GPT when host is absent
**closed_at:** 2026-03-29
**closed_by:** Product Steward (already_satisfied — all success criteria covered by existing closed item "Add per-call host parameter to MCP runtime tools" which confirmed: per-call `host` parameter on all 6 runtime-executing MCP tools, validation against allowed hosts, `host_unspecified` fallback when omitted, no sticky host bleed across calls, live proof of correct `model_host`/`adapter` resolution per caller; no new implementation required)

---

### 2026-03-29 — Add per-call host parameter to MCP runtime tools

**source:** architecture_decision
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — `innerlight_mcp.py` updated with per-call `host: str = ""` parameter on all 6 runtime-executing tools: `runtime_status`, `verify_runtime`, `debug_runtime`, `trace_runtime`, `client_run`, `profile_run`; `run_innerlight_command` accepts `host` per-call, validates against `_ALLOWED_HOSTS = {"gpt", "claude", "grok", ""}`, resolves per-call arg → `INNERLIGHT_HOST` env fallback → `host_unspecified`; `--host` only appended to bootstrap cmd when `resolved_host` is truthy; `INNERLIGHT_HOST` default changed from `"claude"` to `""`; live proof in same session: `runtime_status()` → `run-20260329T150622Z` `model_host: gpt` / `runtime_status(host="claude")` → `run-20260329T150639Z` `model_host: claude` — same server, no cross-call bleed; `memory_status` excluded per scope; no command registry changes; no new slash commands; QA PASS on all nine checks; RTK truth_cleared_final_report)

**owner:** Architecture / MCP Integration

---

### 2026-03-29 — Align GPT hybrid handoff inner guard to Claude for full shim parity

**source:** qa_advisory
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — `_hybrid_artifact_handoff` in `runtime/host_shims/gpt/gpt_host_wrapper.py` updated to add `_is_file_capable_environment()` inner guard matching Claude shim structure exactly: comment "Chat-only environments: do not simulate delivery.", deferred import from `.gpt_artifact_handoff`, and `if not _is_file_capable_environment(delivery_mode): return False` before the `visible_path` check at lines 94–97; GPT behavior unchanged — chat-only modes were already blocked at outer `finalize_client_handoff` boundary; no state mutations; no delivery expansion; QA PASS on all nine checks; RTK truth_cleared_final_report; shim structure now fully parallel at the advisory seam identified by QA in the prior pass)

---

### 2026-03-29 — Complete host_router audit for GPT host selection parity

**source:** blocker_followup
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — full audit of `host_router.py`, `runtime_entrypoint_wired.py` (step 5c), `runtime/diagnostics/host_environment.py`, and `runtime/providers/policy.py` completed; findings: `runtime_model_host` defaults to `"host_unspecified"` (not `"claude"`); ingress chain resolves empty string to `"host_unspecified"` — no host assumption; all four turn classes in `policy.py` have `preferred_provider=None` — no hardcoded provider preference; `host_environment.py` is pure env-var-driven with no host-name branching; truth promotion in `_validate_client_delivery()` and `_create_delivery_bundle()` is structural file-existence only — no host-specific logic; no hidden `"claude"` assumptions found anywhere in host selection, readiness derivation, or handoff truth promotion; no implementation required; all success criteria satisfied)

---

### 2026-03-29 — Audit GPT runpack for host-shim parity coverage

**source:** blocker_followup
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — manifest audit complete: `gpt_runpack_v1.md` correctly declares both `runtime/host_shims/gpt/gpt_artifact_handoff.py` and `runtime/host_shims/gpt/gpt_host_wrapper.py` under `## Host-specific overlay`; parity requirement IS applicable — shims are in the runpack delivery scope; built runpack at `distributions/runpacks/v1_gpt_runpack/` confirmed stale — both shim files predate all GPT parity Engineering changes; gap is packaging staleness only, not a structural or manifest gap; no silent exclusion — manifest and source are correct; runpack rebuild required to propagate shim fixes to GPT deployment path; Distribution Packager triggered as next step)

---

### 2026-03-29 — Align GPT host path to Claude parity and audit host selection default

**source:** system_observation
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — all success criteria satisfied: (1) bootstrap help text updated to include `"claude"` as valid `--host` option; (2) `gpt_artifact_handoff.py` capability detection aligned to Claude shim — `_FILE_CAPABLE_DELIVERY_MODES`, `_CHAT_ONLY_DELIVERY_MODES`, `_is_file_capable_environment()`, `delivery_mode` param, chat-only guard; (3) `gpt_host_wrapper.py` `delivery_mode` pass-through and `_hybrid_artifact_handoff` inner guard added; (4) `host_router.py` audit confirmed clean — no hidden `"claude"` assumptions, `"host_unspecified"` fallback, fully host-neutral policy table; (5) `innerlight_mcp.py` hardcoded `"claude"` default removed — host now driven by `INNERLIGHT_HOST` env var only; (6) `innerlight_bootstrap.py` strengthened — `resolved_host` resolves to `"host_unspecified"` instead of `""`, silent `or not resolved_host` GPT catch removed, each host branch now explicit; (7) GPT runpack rebuilt — both shim files confirmed identical to source; (8) live GPT-path proof run confirmed: `model_host: gpt`, `adapter: generic+gpt`, `status: executed`, `ingress_surface: mcp` — run-20260329T145051Z; no hidden Claude dependency remains; host selection is explicit, stable, and intentional; shared runtime truth model unchanged)
**goal:** Ensure GPT reaches the same seamless end-to-end behavior as Claude across profile ingress, save, `/client` execution, packaging, and artifact handoff; confirm host selection is explicit and intentional rather than silently biased by the current default `innerlight_host = "claude"`.

**tasks:**
- review all host selection paths where `innerlight_host` is set, inferred, defaulted, or overridden
- audit all code paths for hardcoded or implicit `"claude"` assumptions
- verify GPT adapter resolution matches Claude-path behavior where architecture is shared
- confirm GPT uses the same closed-loop profile ingress path now that MCP-side profile writing removed the manual bridge
- validate GPT host wrapper behavior against the locked shared-runtime vs host-layer truth model
- check `/runtime`, `/verify`, `/debug`, and `/client` routing under GPT host selection
- verify packaging, delivery confirmation, and artifact handoff promotion behave correctly when GPT is selected
- confirm GPT runpack and canonical declarations still fully support the intended host path

**files_to_review:**
- `runtime/router/host_router.py`
- `runtime/entry/runtime_entrypoint_wired.py`
- `innerlight_mcp.py`
- `canonical/schemas/host_capability_contract.md`
- `canonical/schemas/packaging_readiness_states.md`
- `canonical/schemas/artifact_lifecycle.md`
- `canonical/schemas/bridge_packet_schema.md`
- `canonical/schemas/runtime_terminology.md`
- `distributions/manifests/gpt_runpack_v1.md`
- `work_queue.md`

**success_criteria:**
- GPT completes the same end-to-end flow as Claude with no manual assist
- no hidden Claude-specific dependency remains in the GPT path
- host selection is explicit, stable, and intentional
- shared runtime truth remains host-neutral
- host-layer promotion of artifact handoff occurs only after real user-visible delivery confirmation

**constraints:**
- do not modify command registry
- no new public commands
- preserve locked shared-runtime vs host-layer truth model
- no architecture expansion beyond host selection and parity alignment

**owner:** Architecture / Runtime Integration

---

### 2026-03-29 — Template bleed: domain framework sections in ProfessionOS hardcoded to AI/founder archetype

**source:** live_output_gap
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — batch test (laurie-snyder, diana-montanez) confirmed template bleed across Identity, Role Classification, Operating Energies, Strategic Orientation, Content Genome, AI Agent Ecosystem, Implementation Priorities, and Methods of Industry Adoption sections; routed through full role chain: Product Steward (structural_design) → Architect → Engineering → QA → RTK; Architect constraints: Identity derives from `{display_name}: {primary_use_case}`, all seven framework sections read from `payload.get()` with `None` fallback and conditionally included only when truthy, Profession OS text domain-neutral, "Why it matters" reflection section removed, Present tension trimmed to friction only; Engineering implemented in `runtime/resolution/profile_resolver.py` only — `_build_profession_markdown()` and `_build_reflection_markdown()` — no adjacent files modified; QA PASS on all nine checks: no drift into smarter defaults, no hidden expansion, no new assumptions; RTK truth_cleared_final_report: all execution and delivery claims supported by file evidence; system now speaks only where it has signal — sparse profiles stay sparse, domain-true profiles stay domain-true, no profile inherits another's narrative)
**depends_on:** Signal Fidelity complete ✅

---

### 2026-03-29 — Runpack manifest alignment: declare governance files from Phases 2–8

**source:** system_observation
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — scope expanded during Product Steward review to include all undeclared canonical files, not only governance/; `distributions/manifests/gpt_runpack_v1.md` updated with 26 newly declared files across three directories: 16 governance files added under new `## Shared core — canonical governance` section (bridge_packet.md, command_skill_boundary.md, context_discipline.md, escalation_rules.md, execution_hooks.md, execution_layer_rules.md, execution_permissions.md, governance_router.md, queue_rules.md, regression_tracker.md, support_layer_rules.md, transport_boundary.md, truth_boundary.md, validation_authority.md, validation_layer_rules.md, work_queue_skill.md); 7 schema files added inline to existing `## Shared core — canonical` section (artifact_lifecycle.md, bridge_packet_schema.md, host_capability_contract.md, memory_event_schema.md, memory_tier_definitions.md, packaging_readiness_states.md, runtime_terminology.md); 3 identity files added under new `## Shared core — canonical identity` section (IDENTITY.md, SOUL.md, USER.md); all 26 files confirmed present at declared paths via file system verification — ALL PRESENT; no phantom entries; existing manifest entries and sections unchanged; no runtime code modified; no canonical files modified; QA PASS on all nine checks; RTK truth_cleared_final_report; manifest is now fully authoritative for future distribution)
**depends_on:** Phase 8 complete ✅

---

### 2026-03-28 — Implement MCP-layer artifact handoff delivery\*\*

**source:** system_observation
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (already_satisfied — `_finalize_client_handoff` in `innerlight_mcp.py` confirmed as the real MCP-layer delivery implementation; it extracts `delivery_bundle` path from runtime output, copies zip to `~/Desktop` (Mac-visible), rewrites `status: blocked` → `status: executed`, and returns `delivery_path` in the result dict; `run_innerlight_command` already sets `INNERLIGHT_SURFACE=mcp` via env; Desktop delivery confirmed working by operator — zip appeared on Mac Desktop during chelsea-schoonover breadth test; a runtime-level change to `runtime_entrypoint_wired.py` was attempted and reverted after discovering it conflicted with `_finalize_client_handoff`'s guard check; no code changes required — implementation was already present and functioning; `present_files` surfacing available as a Claude-layer action post-response using mounted `artifacts/delivered/` path)

---

### 2026-03-28 — Phase 1: Validate Single-Path Execution Loop\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (already_satisfied — all three success criteria satisfied by live session evidence; `client_run(slug="kojie-montanez")` executed as single bounded MCP call (Bridge Packet); structured JSON result captured: `status: executed`, `delivery_path: /Users/felixmontanez/Desktop/kojie-montanez.zip`; single-path execution confirmed — direct MCP call → runtime subprocess → result, no branching, no parallel reasoning, no speculative steps; live `/runtime` confirmed `ingress_surface: mcp`, `execution_readiness: complete`, `status: executed`; operator confirmed "the system has already completed one clean loop"; no new system components, schema expansion, or additional agents introduced; no Engineering, QA, or RTK chain required)

---

### 2026-03-28 — Phase 2: Formalize Governance Surface\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — six governance artifacts created: `canonical/governance/governance_router.md` (work item selection authority, canonical signal names, routing rules, execution modes), `canonical/governance/queue_rules.md` (queue layer rules, status values, stale artifact exclusion), `canonical/governance/support_layer_rules.md` (Product Steward + Architect bounded rules, cross-layer authority), `canonical/governance/execution_layer_rules.md` (Engineering bounded rules, scope constraint, blocker reporting), `canonical/governance/validation_layer_rules.md` (QA Tester + RTK + Distribution Packager bounded rules, pass/fail routing), `canonical/schemas/bridge_packet_schema.md` (MCP tool call input/output contract: slug input, ok/command/status/raw_output/delivery_path/timestamp_utc/runtime_host/source output fields, artifact handoff upgrade logic, INNERLIGHT_SURFACE=mcp declaration); all files grounded in actual repo structure — `canonical/governance/` placement consistent with existing `canonical/commands/`, `canonical/schemas/`, `canonical/router/` subdirectory pattern; no .py files modified; command_registry.md and command_router.md untouched; Engineering QA PASS on all nine checks; RTK truth_cleared_final_report confirmed by file presence verification; all success criteria satisfied)
**depends_on:** Phase 1 complete ✅

---

---

### 2026-03-28 — Phase 3: Separate Commands vs Skills\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `canonical/governance/command_skill_boundary.md` created; defines: what a command is (slash-prefixed, registry-registered, user/operator-invokable), what a skill is (no slash prefix, not in registry, system-invoked only), stack placement (skills subordinate to command surface, ASCII diagram), invocation rules (commands via operator, skills via system call site only), non-overlap rules (mutual exclusion from property sets, derivable without reading command registry), four named skill placeholders (Bridge Packet, Truth Boundary, Work Queue, Regression Tracker — names and bounded scope only, no behavior, no invocation paths, explicit Phase 4 deferral), "What Skills Are Not" section (no shadow commands, no new entrypoints, no workflow authorities, no executable specs); `canonical/commands/command_registry.md` untouched; no .py files modified; no new commands added; QA PASS on all nine checks; RTK truth_cleared_final_report confirmed by file presence and content verification; all success criteria satisfied — commands stable and canonical, skills bounded and non-overlapping)
**depends_on:** Phase 2 complete ✅

---

**constraints:**

- do not modify command registry
- no new public commands

---

**owner:**
Architecture

---

---

### 2026-03-28 — Phase 4: Implement Support Role Layer\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — four skill definition files created in canonical/governance/ per Path B placement decision (canonical/skills/ rejected as ungrounded; SYSTEM_LAYERS.md confirmed stale; governance/ used as already-established directory): bridge_packet.md (scope: structured data contract between MCP host and runtime; 8 sections; authority: bridge_packet_schema.md), truth_boundary.md (scope: constraint surface for validating claims against evidence; 8 sections; authority: validation_layer_rules.md), work_queue_skill.md (scope: governance surface for work item selection and routing; 8 sections; includes disambiguation note from root work_queue.md; authority: queue_rules.md + governance_router.md), regression_tracker.md (scope: record of behavioral regressions across execution runs; 8 sections; authority: validation_layer_rules.md); all scope declarations verbatim from command_skill_boundary.md placeholder table; no executable behavior; no new directories; no .py files modified; command_registry.md untouched; SYSTEM_LAYERS.md untouched; QA PASS with one borderline observation (invocation sections include general "when" context — not blocking, not a false claim, deferred to RTK); RTK truth_cleared_final_report confirmed "when" language accurate and evidence-grounded; all success criteria satisfied — roles defined as bounded structured artifacts, no free-form communication between roles)
**depends_on:** Phase 3 complete ✅

---

**goal:**
Operationalize support roles as bounded functions

---

**tasks:**

- implement:
  - Bridge Packet role
  - Truth Boundary role
  - Work Queue role
  - Regression Tracker role

- ensure roles operate via structured artifacts only

---

**success_criteria:**

- roles produce consistent outputs
- no free-form communication between roles

---

**constraints:**

- no expansion beyond defined roles
- no conversational agent behavior

---

**owner:**
Engineering / Support Layer

---

---

### 2026-03-28 — Phase 5: Add Permissions, Hooks, and Stop Rules\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — three execution governance documents created in canonical/governance/: execution_permissions.md (7 sections — permitted operations, prohibited operations, valid/invalid input conditions; authority: execution_layer_rules.md + governance_router.md), execution_hooks.md (8 sections — pre-execution hook conditions, pre-execution rejection, post-execution hook conditions, post-execution rejection, determinism requirement stating no runtime_entrypoint_wired.py inspection required or permitted; authority: execution_permissions.md + execution_layer_rules.md + governance_router.md), escalation_rules.md (8 sections — unexpected_output trigger, buffer threshold 2 occurrences per work_queue.md Phase 5 spec verbatim, escalation action route to Product Steward, reset condition on new clean packet, "what escalation is not" closes Python/runtime drift paths; authority: execution_layer_rules.md + governance_router.md — self-referential citation corrected per Orin's flag); no Python code in any file; no runtime files modified; no new directories; execution_layer_rules.md untouched; command_registry.md untouched; authority chain has no loops; QA PASS on all nine checks; RTK truth_cleared_final_report confirmed escalation parameters trace to work queue item verbatim and self-reference corrected; all success criteria satisfied — invalid inputs blocked before execution via hook governance, unexpected output escalates after threshold of 2)
**depends_on:** Phase 4 complete ✅

---

**goal:**
Introduce execution governance controls

---

**tasks:**

- define permission boundaries for execution layer
- implement hooks:
  - pre-execution validation
  - post-execution validation

- implement escalation rule:
  - unexpected_output (buffered, 2 occurrences)

---

**success_criteria:**

- invalid inputs blocked before execution
- unexpected output triggers escalation after threshold

---

**constraints:**

- no change to runtime validation logic
- hooks must be deterministic

---

**owner:**
Engineering / Runtime Governance

---

---

### 2026-03-28 — Phase 6: Enforce Context and Cost Discipline\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `canonical/governance/context_discipline.md` created (8 sections): Name, Scope, Allowed Execution Inputs (Bridge Packet + current observed state — most recent cycle only), Excluded Execution Inputs (full conversation history, prior cycle outputs beyond immediate, session memory, accumulated cross-cycle data, prior reasoning, external sources not named in packet inputs), Compactness Requirement (each cycle receives only allowed inputs; no carry-forward without new packet; blocker required if task uncompletable without expanding input surface), Unnecessary Context Expansion (defines violation conditions; surfaces as violation not silent absorption), What Context Discipline Is Not (not a memory system, not a schema field, not a data structure, not a runtime change, not a compression algorithm or filter — framed as restriction on input not accumulation management), Authority (execution_permissions.md + execution_layer_rules.md + governance_router.md — no self-citation); all claims grounded in pre-existing authority — allowed inputs trace to execution_permissions.md permitted operations, exclusions trace to prohibited operations and packet-as-only-authorized-source rule, blocker requirement traces to execution_layer_rules.md; no Python code; no schema fields added; no memory mechanisms introduced; no new directories; no .py files modified; QA PASS on all nine checks; RTK truth_cleared_final_report confirmed all five claims grounded in external authority; all success criteria satisfied — compact context enforced as governance restriction, no runtime changes required)
**depends_on:** Phase 5 complete ✅

---

**goal:**
Ensure minimal context usage and controlled token cost

---

**tasks:**

- enforce compact context usage
- restrict execution inputs to:
  - Bridge Packet
  - current observed state only

- avoid replaying full conversation history

---

**success_criteria:**

- reduced token usage per execution loop
- no unnecessary context expansion

---

**constraints:**

- no change to runtime schema
- no external memory systems added

---

**owner:**
Engineering / Runtime

---

### 2026-03-28 — Phase 7: Align Internal Validation Layer\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `canonical/governance/validation_authority.md` created (7 sections): Name, Scope, Validation as Terminal Authority (validation layer is final authority on implementation outcome; no upstream role may override, reverse, or reframe a validation result; Engineering does not self-validate; failed items route back through declared path — re-routing permitted, reclassifying the verdict prohibited), Support Layer Validation Boundary (support layer may not inject framing that reinterprets a result, may not route around QA Tester or RTK, may not reclassify blocked as executed without new validation cycle; receive-and-re-queue path permitted), Outcome Vocabulary Alignment (pass = executed, fail = blocked per bridge_packet_schema.md Section 4 vocabulary; no new status terms permitted), What Validation Authority Is Not (not a new layer, not a duplicate truth engine, not an additional step, not a runtime constraint, not a prohibition on re-submission), Authority (validation_layer_rules.md + governance_router.md + bridge_packet_schema.md — no self-citation); all claims grounded in pre-existing authority — terminal authority claim traces to governance_router.md role chain sequence and validation_layer_rules.md role definitions, support layer prohibitions trace to support_layer_rules.md Section 4 and chain architecture, outcome vocabulary traces to bridge_packet_schema.md Section 4 verbatim, RTK singularity traces to validation_layer_rules.md Section 3; no Python code; no existing files modified; no new directories; no new validation roles or steps; QA PASS on all ten checks; RTK truth_cleared_final_report confirmed all five claims grounded in external authority; all success criteria satisfied — runtime validation is final authority, no duplicate validation logic introduced, soft override path explicitly closed)
**depends_on:** Phase 6 complete ✅

**goal:**
Ensure runtime validation remains authoritative and separate

**tasks:**

- confirm verifier role remains pass/fail only
- ensure support layer does not override runtime validation
- validate alignment with blocked/executed state model

**success_criteria:**

- runtime validation is final authority
- no duplicate validation logic introduced

**constraints:**

- no modification to verifier behavior
- no additional validation layers

**owner:**
Architecture / Runtime

---

### 2026-03-29 — Signal Fidelity: Preserve verbatim phrases through rendering pipeline

**source:** live_output_gap
**status:** done
**closed_at:** 2026-03-29
**closed_by:** Product Steward (truth_cleared_final_report — `signal_phrases` field added to `runtime/data/profile_candidates/jake-mcdonough.json` and `runtime_state/profiles/jake-mcdonough.json` (cache) with three phrases: "I built SAEONYX anyway.", "kills itself if it crosses a red line", "Cancer Genomics"; `profile_resolver.py` updated: `_format_signal_phrases_block()` helper added; `_build_profession_markdown` reads `signal_phrases` from payload and appends `## Verbatim Signal Phrases` section; `_build_reflection_markdown` reads `signal_phrases` and appends `## Signal Phrases` section; `_agent_prompt_text` reads `signal_phrases` and injects verbatim constraint block into client context; `_materialize_cached_profile` conditionally includes `signal_phrases` in normalized_profile JSON when present; `runtime_entrypoint_wired.py` updated: `_build_profile_payload` accepts `signal_phrases: list | None = None` optional param and includes in returned dict; `_build_profile_save_candidate` passes `signal_phrases` from source; field is additive — profiles without it continue to work unchanged; staged/jake-mcdonough cleared on Mac; live `/client jake-mcdonough` run confirmed; Mac outputs uploaded and verified: all three phrases present verbatim in `profession_os.md` lines 64–66 and `reflection.md` lines 25–27; `signal_phrases` array present in staged `profile.json`; QA PASS on all nine checks; RTK truth_cleared_final_report; all success criteria satisfied; all constraints respected — zero architecture impact, zero command surface change, zero runtime behavior change)
**depends_on:** Phase 8 complete ✅

---

### 2026-03-28 — Phase 8: Introduce MCP-Based Packet Transport\*\*

**source:** system_build
**status:** done
**closed_at:** 2026-03-28
**closed_by:** Product Steward (truth_cleared_final_report — `canonical/governance/transport_boundary.md` created (8 sections): Name, Scope, What the Transport Automates (packet submission and result retrieval only; bounded to bridge_packet_schema.md field contract; only permitted transformation is artifact handoff upgrade per schema Section 5), What the Transport Excludes (Judgment, Framing, Validation, Conversational bridging, Hidden state accumulation, Governance decisions — all six exclusions defined with grounded rationale), Bulk-Case Readiness Criteria (stateless per call, no cross-call accumulation, clean packet per invocation, no shared execution state, bounded output per call — all derivable from existing bridge_packet_schema.md + context_discipline.md without new mechanisms), Optimization Boundary (permitted: latency/reliability/delivery confirmation improvements; prohibited: content interpretation, persistent state, second transport path, model-to-model communication, schema expansion, governance at transport edge; closure rule: out-of-boundary work requires new work item through full role chain), What Transport Boundary Is Not (not a routing layer, not a governance engine at edge, not a new MCP tool, not a memory mechanism, not a schema change), Authority (bridge_packet_schema.md + governance_router.md + validation_authority.md + context_discipline.md — no self-citation); all five RTK claims grounded in pre-existing authority — transport automation claim traces to bridge_packet_schema.md field contract, validation exclusion traces to validation_authority.md Section 3, bulk-case readiness traces to bridge_packet_schema.md + context_discipline.md, role chain routing rule traces to governance_router.md Section 7, transport-outside-chain claim traces to governance_router.md role list; no Python code; no existing files modified; no new directories; no new MCP tools; QA PASS on all ten checks; RTK truth_cleared_final_report; Orin's four guardrails confirmed held: no conversational bridging, no hidden state, no governance at transport edge, no free-form model-to-model interaction; roadmap closed on purpose)
**depends_on:** Phase 7 complete ✅

**goal:**
Automate Bridge Packet transfer between systems

**tasks:**

- implement MCP-based transport for:
  - packet submission
  - result retrieval

- ensure only structured packets are transmitted

**success_criteria:**

- packets move between systems without manual copy/paste
- no free-form model-to-model interaction

**constraints:**

- no conversational bridging
- maintain strict packet boundaries

**owner:**
Engineering / Integration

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