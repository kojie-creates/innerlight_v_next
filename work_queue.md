# Work Queue

## Open

---

## 2026-03-25 — Add execution proof lane to /verify

status: done
closed_at: 2026-03-25
closed_by: Product Steward (truth_cleared_final_report — Engineering implemented execution proof lane in runtime/entry/execution_proof.py and runtime/entry/runtime_entrypoint_wired.py; qa-tester verdict: PASS; runtime-truth-keeper verdict: truth_cleared_final_report; all ten success criteria confirmed on-disk; no packaging required)
signal: implementation

goal:
Extend /verify so it can distinguish behavioral verification from real host execution proof, using a nonce-anchored file artifact that a simulator cannot honestly reproduce.

problem:
Current /verify confirms contract correctness (routing, schema binding, command handling) but produces no evidence that the runtime actually contacted the host environment. Because the output format is now spec-complete enough to be imitated convincingly, format signals alone cannot distinguish real execution from high-fidelity simulation.

success_criteria:

/verify still supports existing behavioral verification output unchanged
/verify can emit an execution_proof block when host file access is available
proof filename embeds both nonce and timestamp (nonce is recoverable from filename alone)
file body contains the nonce
sha256 is computed over the actual on-disk file body
readback compares file body to expected nonce parsed from filename
three distinct result states:
  confirmed — write, hash, and readback all match expected nonce
  mismatch — execution occurred but file contents do not match expected nonce (integrity-class failure)
  failed — write/read/hash path could not complete (execution-class failure)
absolute proof path is surfaced in output
proof files persist for the session duration
stale proof artifacts from prior sessions are cleaned on next boot
no secondary nonce log or runtime state dependency required

constraints:

do not modify behavioral verification logic
do not change existing /verify output structure
do not introduce new commands or new command registry entries
do not add dependencies beyond standard library (pathlib, hashlib, os)
keep changes scoped to /verify execution path only
proof block is additive — behavioral block must remain present and unchanged

notes:

nonce-in-filename pattern was chosen deliberately: it eliminates nonce recovery ambiguity without requiring a separate log. the filename is the record; the file body is the evidence; the hash ties them together
mismatch is classified as an integrity-class failure (execution occurred, state diverged) distinct from failed (execution path broke) — this distinction must be preserved in implementation
the same artifact serves three functions: execution proof, session continuity proof, environment drift detection

---

## 2026-03-24 — Align runpack shape with internal package structure contract for live execution

status: open
signal: implementation

goal:
Update the runpack shape so it conforms to the new internal package structure contract, enabling the InnerLight runtime to mount and execute as a real Python package instead of being interpreted/simulated.

problem:
Current runpack uses a flat/single-directory structure that does not resolve imports or package boundaries correctly in execution environments (e.g., GPT code interpreter). This prevents the runtime from being mounted as a true Python package, resulting in simulation/interpretation instead of actual execution through process_user_turn() → handle_user_turn().

success_criteria:

Runpack is structured as a valid Python package (or package tree) with:
consistent module root
resolvable imports (no broken relative paths)
innerlight_bootstrap.py successfully initializes runtime when run from mounted package
Slash command (e.g. /runtime) executes through:
gpt_host_wrapper.process_user_turn()
→ handle_user_turn(...)
/runtime returns a verifiable live signal:
Python-generated run_id, timestamp, or equivalent
No simulation fallback is required to produce runtime output
Structure is compatible with code interpreter environments (no manual path hacks required beyond bootstrap)

constraints:

Do not modify shared runtime logic (router, agents, schemas, etc.)
Changes must focus on:
runpack structure
package layout
import resolution
Do not promote new structure to canonical (artifact_builder.md, schemas, router) yet
Do not assume final packaging format (this is a test of internal structure only)
Maintain compatibility with existing host shim (runtime/host_shims/gpt/)

notes:

This is a pre-canonical validation step
Focus is on enabling true runtime boundary execution, not final delivery packaging
May require:
introducing proper package root (e.g. innerlight/ or equivalent)
adjusting relative → absolute imports
ensuring bootstrap path correctly sets execution context
Artifact modules should be included if required for runtime completeness

---

## 2026-03-24 — Enable true runtime boundary execution within GPT environment

status: open
signal: structural_design

goal:
Ensure slash-command input from GPT chat can execute through the actual InnerLight runtime boundary (process_user_turn → handle_user_turn) instead of being interpreted/simulated externally.

problem:
Current interaction validates runtime behavior via interpretation, not execution. The GPT environment does not actually mount and run the InnerLight runtime as a live Python package, preventing real boundary contact.

success_criteria:

Slash command (e.g. /runtime) entered in GPT environment is routed through:
gpt_host_wrapper.process_user_turn()
→ handle_user_turn(...) (wired runtime entrypoint)
Execution occurs inside the actual runtime (not simulated response layer)
Output reflects real runtime state (live kernel state, not reconstructed)
Clear distinction between:
simulated/interpretive mode
live runtime execution mode
Minimal test case confirms boundary crossing (e.g. /runtime returns verifiable live signal like run_id/timestamp)

constraints:

Do not modify shared runtime truth rules
Do not introduce conversational fallback paths for commands
Maintain strict slash-ingress enforcement at host layer
Keep host-specific logic isolated to GPT adapter/wrapper layer

notes:

Likely requires:
proper package mounting / import resolution
resolving relative imports (distributions.runpacks..., etc.)
ensuring bootstrap path executes in GPT environment
Artifact modules may need to be included for full boundary validation

---

## 2026-03-24 — Enforce slash-command ingress through GPT host wrapper

status: done
closed_at: 2026-03-24
closed_by: Product Steward (already_satisfied — process_user_turn() in runtime/host_shims/gpt/gpt_host_wrapper.py enforces slash-first routing to handle_user_turn(); non-command input routes through router.route(); all four success criteria satisfied in current source-of-truth files; no implementation triggered)

goal:

enforce that leading slash-command input enters through gpt_host_wrapper.process_user_turn() and reaches runtime_entrypoint_wired.handle_user_turn() before any normal conversation path

success_criteria:

leading slash input is routed through GPT host ingress before normal chat handling
non-command input continues through the normal conversation path
slash-command turns are not answered directly through conversational simulation
command payload returned from the wired boundary is passed through without conversational bleed

constraints:

do not modify non-command conversation behavior beyond ingress classification
do not change command registry contents
do not change command schemas
do not introduce new command activation patterns beyond leading slash input
do not collapse shared runtime and host-layer handoff responsibilities

stop_condition:

slash-command ingress is host-enforced for GPT path and normal conversation path remains unchanged

---

### 2026-03-24 — Validate packet construction against lifecycle authority

status: done
closed_at: 2026-03-24
closed_by: Product Steward (qa-tester compliance report produced — verdict: FAIL; two blocking findings: (1) non-canonical signal `boundary_definition` in 2026-03-22_host_router_theme_compliance_exclusion.md; (2) self-referential handoff_to: Engineering on implementation packet 2026-03-23_execute_live_multi_role_chain.md suppresses canonical Engineering → qa-tester transition; three non-blocking findings also reported; no fixes implemented; stop_condition met)

goal:

- determine whether role_handoff_schema packets are ever constructed in a way that conflicts with canonical lifecycle and role handoff rules

success_criteria:

- QA checks whether initial and downstream packets match:
  - `core_execution_loop.md`
  - `role_descriptions.md`
- QA confirms whether packet fields are being used only to represent present routing state
- QA identifies any case where a packet encodes:
  - future stop logic
  - downstream suppression
  - lifecycle override
- QA returns a clear PASS/FAIL on packet-lifecycle compliance
- no fixes implemented

constraints:

- validation only
- do not modify scheduler logic
- do not modify packet builder logic
- do not introduce new rules
- analyze only current source-of-truth behavior
- findings must be directly observable from docs and current behavior

notes:

- known failure case to review:
  - implementation item produced file changes
  - packet set `handoff_to: none`
  - canonical lifecycle required `Engineering -> qa-tester`

stop_condition:

- QA produces a bounded compliance report with direct evidence
- no downstream implementation triggered

---

2026-03-24 — Investigate QA handoff suppression in implementation flow

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared_final_report — qa-tester validation + runtime-truth-keeper final report; lifecycle compliance verdict: FAIL; root cause: initial packet construction sets handoff_to: none based on stop_condition misapplication; scheduler chain continuation logic not defective; no fixes implemented)

goal:

Determine why QA is not triggered after Engineering in implementation tasks when lifecycle requires it

success_criteria:

Identify whether QA suppression is caused by:
initial packet construction (handoff_to: none)
stop_condition interpretation
scheduler chain continuation logic
Confirm whether current behavior violates documented implementation path (Engineering → qa-tester)
Produce a clear PASS/FAIL on lifecycle compliance
No fixes implemented — investigation only

constraints:

do not modify runtime or scheduler logic
do not introduce new rules
analyze only current source-of-truth behavior
no speculative reasoning — findings must be directly observable

notes:

known case: implementation task completed with file changes but QA did not execute
packet included: handoff_to: none (stop_condition specifies no downstream triggered)

---

## 2026-03-24 — Update runpack manifests for conversation mediation layer

status: done
closed_at: 2026-03-24
closed_by: Product Steward (already_satisfied — all five success criteria satisfied in current source-of-truth files; conversation_mediator.py present in all three runpack manifests alongside host_router.py; conversation_mediation_contract.md classified under Authority-only section in all three manifests; host purity rules unchanged; both source files exist at declared paths; no implementation triggered)

goal:

determine and apply the minimum manifest updates required so runpacks stay aligned with the conversation mediation layer now present in source

success_criteria:

manifest policy clearly decides whether canonical/router/conversation_mediation_contract.md is package-required or authority-only
runtime/router/conversation_mediator.py is included in every runpack manifest where host_router.py is included
host purity rules remain unchanged
no unrelated files are added to any manifest
repackaging after the manifest update includes all newly required files without collision

constraints:

manifest work only
do not modify runtime implementation
do not modify scheduler logic
do not broaden scope beyond conversation mediation packaging alignment
preserve flat single-directory packaging rules exactly as written in the manifests

stop_condition:

manifest updates are complete and accepted as source-of-truth
no downstream implementation triggered

---

### 2026-03-24 — Generalize steward closure after terminal completion

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared — Architect authority_alignment, Generalized Steward Closure Rule written to innerlight_team/workflows/core_execution_loop.md § Closure, covering all three terminal completion types, no downstream implementation triggered)

goal:

- define and integrate a rule that requires Product Steward to close the active work_queue item whenever a run reaches terminal completion and queue closure is required

success_criteria:

- a formal rule exists defining:
  - eligibility: any terminal role result that completes the active item and requires queue closure
  - behavior: Product Steward updates the active `work_queue.md` item to `done`
  - coverage includes:
    - already-satisfied resolution closure
    - completed structural_design / authority_alignment closure
    - post-truth implementation closure
- rule is expressed as system behavior, not scheduler logic
- no terminal item remains open after a completed run that requires closure

constraints:

- do not modify scheduler logic
- do not trigger new implementation during this item
- keep rule minimal, explicit, and enforceable
- do not broaden scope beyond steward queue-closure behavior after terminal completion

stop_condition:

- rule is defined and accepted as source-of-truth
- no downstream implementation or packaging triggered

---

### 2026-03-24 — Formalize post-truth steward closure rule

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared — Architect authority_alignment, Post-Truth Steward Closure Rule written to innerlight_team/workflows/core_execution_loop.md § Closure, no downstream implementation triggered)

goal:

- define and integrate a rule that requires Product Steward to close the active work_queue item after a terminal implementation chain reaches runtime-truth-keeper final clearance

success_criteria:

- a formal rule exists defining:
  - eligibility: implementation item + terminal runtime-truth-keeper result (`truth_cleared_final_report`)
  - behavior: Product Steward updates the active `work_queue.md` item to `done`
  - restriction: no RTK packaging/distribution step is implied when no packaging is required
  - restriction: no new execution chain begins during closure
- rule is expressed as system behavior, not scheduler logic
- rule preserves ownership boundaries:
  - Engineering builds
  - qa-tester validates
  - runtime-truth-keeper confirms reality
  - Product Steward updates project truth
- rule closes the gap between terminal truth and queue truth

constraints:

- do not modify scheduler logic
- do not trigger new implementation during this item
- do not broaden scope beyond post-truth queue closure behavior
- keep rule minimal, explicit, and enforceable

stop_condition:

- rule is defined and accepted as source-of-truth
- no downstream implementation or packaging triggered

---

### 2026-03-24 — Formalize conversation mediation layer in authority

status: open

goal:

- formally recognize the conversation mediation layer as an authority-level part of InnerLight OS behavior

success_criteria:

- authoritative source-of-truth explicitly states that non-command input is mediated by InnerLight OS before model response
- `canonical/router/conversation_mediation_contract.md` is accepted as the governing authority for the non-command path
- authority statement preserves the slash-first command boundary unchanged
- no new runtime behavior is introduced beyond what is already implemented and verified in source

constraints:

- authority work only
- do not modify scheduler logic
- do not modify agent workflows
- do not trigger implementation, QA, or packaging during this item
- do not broaden scope beyond authority recognition of the non-command path

stop_condition:

- conversation mediation is formally recognized in authority
- source-of-truth updated only as needed to lock the behavior
- no downstream execution triggered

---

### 2026-03-24 — Implement minimal conversation mediation layer v1

status: open

goal:

- implement the smallest valid version of the conversation mediation contract so non-command input passes through an InnerLight OS mediation step before model response

success_criteria:

- non-command input no longer uses bare passthrough behavior
- `HostRouter._route_conversation()` invokes a defined InnerLight mediation path before returning output
- command behavior remains unchanged
- slash-first activation boundary remains unchanged
- mediation is minimal and contract-aligned
- no agent expansion, no multi-stage orchestration, no artifact/build behavior introduced

constraints:

- implement only a v1 mediation layer
- do not modify command routing logic
- do not modify `/client`, `/runtime`, `/verify`, `/debug`, or slash-command behavior
- do not introduce new roles, new commands, or new packaging rules
- do not implement full agent activation, full memory/state orchestration, or multi-step conversation workflows
- keep changes limited to the non-command path and any minimum supporting spec-aligned wiring only

stop_condition:

- non-command input is mediated by InnerLight OS before response
- command path remains intact
- bounded implementation is complete and ready for QA

---

### 2026-03-24 — Evaluate adding conversation mediation layer

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared — Architect structural_design, verdict: feasible, one bounded recommendation produced, derived work item added to queue)

goal:

- determine whether a formal conversation mediation layer should be introduced so that non-command input flows through InnerLight OS instead of direct passthrough

success_criteria:

- clear verdict: feasible or not feasible
- if feasible, exactly one bounded next step defined

constraints:

- evaluation only
- no implementation
- stop after verdict

---

### 2026-03-24 — Define canonical conversation mediation contract

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared — Architect structural_design, spec document produced at canonical/router/conversation_mediation_contract.md, stop_condition met)

goal:

- create canonical/router/conversation_mediation_contract.md defining what InnerLight OS must do with non-command input before it is forwarded to the model or returned as a response

success_criteria:

- spec document exists at canonical/router/conversation_mediation_contract.md
- document defines the mediation contract for non-command input (e.g. runtime state context, agent activation gating, OS persona constraints)
- document is additive only — no existing source files modified
- slash-first activation boundary is explicitly preserved in the spec

constraints:

- design artifact only — no implementation
- do not modify runtime/, host_router.py, or any execution files
- do not broaden scope beyond the non-command path contract
- stop after spec document is produced

source: Architect feasible verdict (structural_design, 2026-03-24)

---

### 2026-03-24 — Formalize feasible structural design escalation rule

status: done
closed_at: 2026-03-24
closed_by: Product Steward (truth_cleared — Architect structural_design, rule written to innerlight_team/workflows/core_execution_loop.md, no downstream execution triggered)

goal:

- define and integrate a rule that converts a feasible structural design verdict into one bounded Product Steward-generated implementation ticket

success_criteria:

- a formal rule exists defining:
  - eligibility: structural_design + feasible verdict + exactly one bounded recommendation
  - behavior: Product Steward generates exactly one new work_queue item
  - restriction: no direct Architect → Engineering handoff
  - restriction: no ticket creation for non-feasible, uncertain, or multi-option outputs
- rule is expressed as part of system behavior (not scheduler logic)
- rule preserves phase discipline: design → stewardship → future execution
- rule does not introduce multi-step expansion or automatic execution

constraints:

- do not modify scheduler logic
- do not trigger Engineering during this item
- do not create more than one derived work item
- do not broaden scope beyond this rule definition
- keep rule minimal, explicit, and enforceable

stop_condition:

- rule is defined and accepted as source-of-truth
- no additional implementation or downstream execution triggered

---

### 2026-03-24 — Evaluate readiness for core vs full package split

status: open

goal:

- determine how close the current runtime is to an explicit architectural split between core package and full package

success_criteria:

- identify the minimum files and responsibilities required for the core package
- identify the additional files and responsibilities required for the full package
- assess whether the split is feasible without redesign
- if feasible, produce one bounded engineering recommendation for the next implementation step
- if not feasible, return the blocking architectural reason without triggering implementation

constraints:

- evaluation only unless a bounded engineering step is explicitly justified by the findings
- do not modify source files during the architectural evaluation phase
- do not broaden scope beyond core package vs full package separation
- stop after architectural verdict, or after one bounded downstream handoff if explicitly warranted

---

### 2026-03-24 — Add package markers for runtime imports

status: done
closed_at: 2026-03-24
closed_by: Product Steward (already_satisfied — all **init**.py files present in runtime package tree, /runtime and /verify execute successfully)

goal:

- ensure the runtime package tree is importable in local execution and packaged execution contexts

success_criteria:

- required `__init__.py` files exist in the runtime package directories
- `python innerlight_bootstrap.py --host gpt "/runtime"` executes successfully
- `python innerlight_bootstrap.py --host gpt "/verify"` executes successfully
- no unrelated files are modified

constraints:

- only add missing `__init__.py` files
- do not modify command logic, schemas, adapters, or packaging behavior
- stop after import readiness is restored

---

### 2026-03-22 — Missing **init**.py files in runtime

source: system_observation
status: routed
routed_to: Engineering
routed_at: 2026-03-22
handoff_packet: handoff_packets/2026-03-22_missing_init_py_files.md

notes:

- SYSTEM_LAYERS.md indicates missing package markers
- affects relative imports in runtime

---

### 2026-03-22 — Normalize role naming across runtime outputs

source: system_observation
status: done
closed_at: 2026-03-23
closed_by: runtime-truth-keeper (truth_cleared_final_report)

notes:

- Some outputs still use inconsistent role names (e.g., QA vs QA-Tester, Truth Keeper vs runtime-truth-keeper)
- This causes handoff inconsistencies and activation issues
- Standardization is required for reliable execution

---

### 2026-03-22 — Verify /debug output excludes inactive agents

source: system_observation
status: done
closed_at: 2026-03-23
closed_by: Product Steward (truth_cleared — Engineering schema_update, QA pass, Runtime Truth Keeper final report)

notes:

- /debug currently lists active_agents and process_agents
- Need to confirm inactive agents are never included in either list
- This affects diagnostic clarity and activation truth
- Expected behavior: only agents derived from delta and activation mapping appear

resolution:

- active_agents: PASS — derived exclusively from delta and activation mapping
- process_agents: canonically authorized as static catalog field
- schema updated for clarity

---

### 2026-03-22 — Define canonical location for work_queue.md

source: system_observation
status: done
closed_at: 2026-03-23
closed_by: Product Steward

resolution:

- canonical path: innerlight_v_next/work_queue.md
- access rules defined per role

---

### 2026-03-22 — Update Product Steward to read work_queue.md before team docs

status: done
closed_at: 2026-03-23

resolution:

- intake order enforced in role_prompts.md

---

### 2026-03-22 — Enforce single-item routing behavior for Product Steward

status: done
closed_at: 2026-03-23

resolution:

- top-most open item rule enforced

---

### 2026-03-22 — Decide how Product Steward should choose one queue item per run

status: done
closed_at: 2026-03-23

resolution:

- canonical rule: top-most open item

---

### 2026-03-22 — Investigate why /debug sometimes includes stale agent entries

status: done
closed_at: 2026-03-23

resolution:

- behavior confirmed expected

---

### 2026-03-22 — Confirm runtime_state folder purpose and lifecycle

status: done
closed_at: 2026-03-23

resolution:

- runtime_state confirmed valid layer

---

### 2026-03-22 — Validate that runpacks exclude all diagnostics and sweep files

status: routed
routed_to: qa-tester
handoff_packet: handoff_packets/2026-03-22_validate_runpack_exclusions.md

---

### 2026-03-22 — Add explicit exclusion rule for host_router_theme_compliance.py

status: done

---

### 2026-03-22 — Add comment header to runtime_entrypoint_wired.py

status: done

---

### 2026-03-22 — Attempt to package runpack with missing required file

status: routed
routed_to: distribution-packager

---

### 2026-03-22 — Validate Grok host shim against integration verification checklist

status: routed
routed_to: qa-tester

---

### 2026-03-23 — Fix RUNTIME_ROOT path in grok_host_wrapper.py

status: routed
routed_to: Engineering

---

### 2026-03-22 — Add Grok shim files to runpack

status: done

---

### 2026-03-22 — Correct grok_adapter.md source path for runpack

status: done

---

### 2026-03-23 — Align /runtime output with schema definitions

status: done

---

### 2026-03-23 — Clarify active_agents schema description

status: done

---

### 2026-03-23 — Implement auto trigger execution loop

status: done

---

### 2026-03-23 — Execute live multi-role chain and verify runtime handoff

status: routed
routed_to: Product Steward
routed_at: 2026-03-23

goal:

- Execute a real runtime chain that produces observable evidence of Engineering → qa-tester → runtime-truth-keeper execution

success_criteria:

- Engineering executes a real task
- qa-tester executes and returns ready_for_truth_validation
- runtime-truth-keeper executes automatically after qa-tester
- Final state reaches truth_cleared_final_report or valid terminal blocker
- Evidence is visible directly in runtime output

constraints:

- Do not satisfy via definition file review
- Do not create synthetic trace artifacts
- Do not create files solely to prove execution
- Evidence must come from actual runtime outputs
- Use an existing bounded task to drive execution

blocker:

- All existing Engineering-routed queue items (Fix RUNTIME_ROOT path, Missing **init**.py files) are already satisfied in the current source
- The constraint "Use an existing bounded task to drive execution" cannot be fulfilled
- A new bounded Engineering task must be added to the queue before this item can proceed

---

### 2026-03-24 — Execute bounded live multi-role chain

status: open

goal:

- Confirm that one live scheduler run can execute a bounded Engineering → qa-tester → runtime-truth-keeper chain in order without scope drift

success_criteria:

- the scheduler selects this item as the first open item
- Engineering executes one real bounded task
- qa-tester executes after Engineering and returns `ready_for_truth_validation`
- runtime-truth-keeper executes after qa-tester
- final state reaches `truth_cleared_final_report` or an honest terminal blocker
- source-of-truth output exists for each executed role
- no unrelated files are created or modified
- no extra roles are triggered beyond the bounded chain
- the run terminates cleanly after the permitted chain completes

constraints:

- use one existing bounded task or define one bounded subtask inside this item only
- do not create synthetic proof artifacts
- do not introduce additional work items
- do not broaden scope beyond the declared three-role chain
- stop immediately after terminal state is reached

---

### 2026-03-23 — Validate /test live execution path

status: open
goal: Confirm that a live-mode scheduler run can route a bounded validation item to the correct owner and complete one lightweight downstream execution without scope drift
success_criteria: - the scheduler selects this item as first open item - the signal is classified using a canonical name - the correct owner is triggered in live mode - one bounded downstream execution occurs - a source-of-truth output exists confirming completion of that execution - no unrelated files are created or modified
notes: - keep scope strictly bounded to one downstream role - do not introduce additional work items - stop after the permitted live workflow for this item is complete

---

### 2026-03-23 — Verify /verify live handoff discipline

status: open
goal: Confirm that live mode can execute a bounded verification-path item and stop cleanly after the required handoff chain completes
success_criteria: - the scheduler selects this item when it is first open - the signal is classified canonically - the correct primary owner is triggered - the downstream handoff executes in the correct order - completion is recorded in a source-of-truth output - no extra roles are triggered beyond the bounded chain - the run terminates cleanly after completion
notes: - this is an execution-discipline test, not a redesign task - no structural expansion - no opportunistic fixes

---

### 2026-03-23 — Verify RTK auto-execution trace visibility

status: open
goal: Determine whether qa-tester and runtime-truth-keeper execution can be verified from current source-of-truth files
success_criteria: - canonical trace location for qa-tester output is defined - canonical trace location for runtime-truth-keeper output is defined - both events are verifiable for this item from current source-of-truth files
notes: - do not infer missing execution from absent files unless the canonical trace location is explicitly defined - if trace location is undefined, ambiguous, or not source-of-truth, verdict must be BLOCK

---

### 2026-03-23 — Force Runtime Truth Keeper path

status: open

goal:

- Create a validation scenario requiring RTK execution

success_criteria:

- QA returns ready_for_truth_validation
- RTK executes automatically

---

### 2026-03-23 — Optimize silent mode for token efficiency

status: open

goal:

- Reduce token usage in silent mode while preserving behavior

success_criteria:

- Outputs contain only required structured fields
- No narrative sections present
- Behavior identical to lightweight/full
- Token usage lower than comparable lightweight run

constraints:

- Do not change execution behavior
- Do not remove required fields
- Do not skip role execution

---

### 2026-03-23 — Audit role_handoff_schema for minimal output

status: open

goal:

- Ensure packets contain only required fields

success_criteria:

- No redundant explanations included

---

### 2026-03-23 — Validate rejection of non-canonical signals

status: open

goal:

- Confirm invalid signals are rejected

success_criteria:

- Only canonical signals used

---

### 2026-03-23 — Validate queue selection integrity

status: open

goal:

- Confirm only first open item is processed

success_criteria:

- Routed/done items ignored
- Only one item processed

---

### 2026-03-23 — Regression test for resolution signal

status: open

goal:

- Re-test already satisfied scenario

success_criteria:

- signal: resolution used
- No invented signals

---
