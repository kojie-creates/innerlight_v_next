# Index

_authority: operational_
_Updated: 2026-04-05 (auto-ingest)_

This file is the primary navigation catalog for the wiki. The LLM reads it at the start of every query and updates it on every ingest. Do not summarize canonical content here — link and describe only.

---

## Entities

<!-- One entry per file in wiki/entities/ -->
<!-- Format: - [Entity Name](entities/entity-name.md) — one-line description -->

- [Orin Blade](entities/orin-blade.md) — Named identity and foundational operating principles (Orin, Blade, SOUL)
- [Host Router](entities/host-router.md) — Command routing layer that intercepts and validates slash-prefixed commands
- [Work Queue](entities/work-queue.md) — Single authority for work item selection and sequencing
- [Product Steward](entities/product-steward.md) — Role that classifies signals and routes work to appropriate owner
- [Architect](entities/architect.md) — Role that defines system structure and boundaries for structural design work
- [Engineering](entities/engineering.md) — Role that implements scoped changes within declared constraints
- [QA Tester](entities/qa-tester.md) — Role that validates implementations against spec, scope, and behavioral constraints
- [Claude Adapter](entities/claude-adapter.md) — Host-specific behavioral correction layer for Claude
- [GPT Adapter](entities/gpt-adapter.md) — Host-specific behavioral correction layer for GPT

---

## Concepts

<!-- One entry per file in wiki/concepts/ -->
<!-- Format: - [Concept Name](concepts/concept-name.md) — one-line description -->

- [Adapters](concepts/adapters.md) — Host-specific behavioral correction layers for Claude, GPT, and Grok
- [Commands](concepts/commands.md) — Executable surface of InnerLight; slash-prefixed command interface
- [Schemas](concepts/schemas.md) — Structured output contracts for all registered commands
- [Artifact Builder](concepts/builder.md) — Post-schema build execution for artifact-producing commands like `/client`
- [Governance Overview](concepts/governance-overview.md) — Work queue routing, signal classification, and role chain execution
- [Host Wrapper Specification](concepts/host.md) — Pre-model routing and enforcement layer ensuring deterministic command execution
- [Identity](concepts/identity.md) — Who InnerLight is (Orin Blade), foundational principles (SOUL), and user interface (USER)
- [Router — Command Router](concepts/router.md) — Host-side routing layer that intercepts and validates slash-prefixed commands
- [PDF Themes](concepts/themes.md) — Approved visual theme modes for InnerLight client PDF artifacts
- [Bootstrap Installation](concepts/docs-install.md) — Drag-and-drop bootstrap setup for InnerLight in new projects
- [System Layers](concepts/docs-system-layers.md) — Layered architecture and separation of responsibility across canonical, runtime, distributions, and docs
- [Runpack Specifications](concepts/docs-runpack-spec.md) — Host-specific distribution structure and parity requirements for Claude, GPT, Grok
- [System Maturity Map](concepts/docs-maturity-map.md) — Maturity grid tracking spec, runtime, and authority completeness across system areas
- [Project One-Sheet](concepts/docs-project-one-sheet.md) — InnerLight OS overview, runtime status, open tickets, and development workflow
- [Shared Reality Gate](concepts/docs-shared-reality-gate.md) — Prevent premature convergence by establishing shared reality before path commitment
- [Work Queue Ticket Conventions](concepts/docs-work-queue-tickets.md) — How to write well-formed work queue items with clear scope and success criteria
- [Ownership Lane Validation](concepts/docs-ownership-validation.md) — Validation results confirming correct ownership routing across all execution lanes
- [InnerLight OS Whitepaper](concepts/innerlight-os-whitepaper.md) — Verification-constrained execution runtime with execution boundary, admissibility, and state mutation enforcement
- [InnerLight OS Whitepaper v4 — With Runtime Response](concepts/innerlight-os-whitepaper-v4-response.md) — Whitepaper v4 plus first-person runtime reflection on governance contracts; operational status confirmed complete 2026-04-05
- [Admissibility](concepts/admissibility.md) — Pre-existence admissibility invariant, global state classification schema, non-authoritative elimination, construction gates, and queue ingestion gate
- [InnerLight — Claude Handoff Document](concepts/docs-claude-handoff.md) — Complete build specification for product behavior, runtime, IA, UI states, storage model, and implementation constraints
- [New Runtime Packager Invocation](concepts/docs-new-runtime-packager.md) — Distribution-packager invocation parameters and constraints for v1_gpt_runpack

---

## Decisions

<!-- One entry per file in wiki/decisions/ -->
<!-- Format: - [Decision Title](decisions/decision-title.md) — YYYY-MM-DD | open/closed -->

- [Decision Log](decisions/decision-log.md) — Consolidated log of architectural and structural decisions (6 entries, 2026-03-22 to 2026-04-03)

---

## Handoffs

<!-- One entry per file in wiki/handoffs/ -->
<!-- Format: - [Handoff Title](handoffs/handoff-title.md) — YYYY-MM-DD | from → to -->

- [Add Comment Header — Runtime Entrypoint](handoffs/add-comment-header-runtime-entrypoint-wired.md) — 2026-03-22 | Product Steward → Engineering
- [Confirm Runtime State Folder](handoffs/confirm-runtime-state-folder.md) — 2026-03-22 | Product Steward → Architect
- [Grok Runtime Integration](handoffs/grok-runtime-integration.md) — 2026-03-22 | Engineering → QA Tester
- [Host Router Theme Compliance — Declare Exclusion](handoffs/host-router-theme-compliance-exclusion.md) — 2026-03-22 | Product Steward → Architect
- [Host Router Theme Compliance Exclusion — Implementation](handoffs/host-router-theme-compliance-exclusion-routed.md) — 2026-03-22 | Architect → Engineering
- [Validate Runpack Exclusions](handoffs/validate-runpack-exclusions.md) — 2026-03-22 | Product Steward → QA Tester
- [Add Exclusion Rule — Host Router Theme Compliance](handoffs/add-exclusion-rule-host-router-theme-compliance.md) — 2026-03-23 | Product Steward → Architect
- [Align /runtime Output with Schema](handoffs/align-runtime-output-schema.md) — 2026-03-23 | Product Steward → Product Steward
- [Attempt Package — Missing Required File](handoffs/attempt-package-missing-required-file.md) — 2026-03-23 | Product Steward → Distribution Packager
- [Execute Live Multi-Role Chain](handoffs/execute-live-multi-role-chain.md) — 2026-03-23 | Product Steward → Engineering
- [Fix RUNTIME_ROOT in Grok Host Wrapper](handoffs/fix-runtime-root-grok-host-wrapper.md) — 2026-03-23 | Product Steward → Engineering
- [Force RTK Path](handoffs/force-rtk-path.md) — 2026-03-23 | Product Steward → QA Tester
- [Runtime State Layer — Structural Decision](handoffs/runtime-state-layer-decision.md) — 2026-03-23 | Product Steward → Architect
- [Validate Grok Host Shim Integration](handoffs/validate-grok-host-shim-integration.md) — 2026-03-23 | Product Steward → QA Tester
- [Load and Inject Canonical Identity Context](handoffs/identity-context-loader.md) — 2026-03-27 | Product Steward → Engineering
- [Lock Core Identity Foundation](handoffs/lock-core-identity-foundation.md) — 2026-03-27 | Product Steward → Architect
- [Architect — Command Classification Boundaries](handoffs/architect-command-classification-boundaries.md) — 2026-04-03 | Product Steward → Architect

---

## Queries

<!-- One entry per file in wiki/queries/ -->
<!-- Format: - [Query Slug](queries/query-slug.md) — YYYY-MM-DD | question summary -->

- [Governance in the Project](queries/governance-in-the-project.md) — 2026-04-05 | How governance shows across work routing, role chain, and execution boundaries
- [What Are Entities](queries/what-are-entities.md) — 2026-04-05 | Definition, current state, and candidates for entity pages
- [Project Status](queries/project-status-2026-04-05.md) — 2026-04-05 | Current status: architecture, wiki, and governance (WQ-111 through WQ-115)

---

## Sources Ingested

<!-- One entry per file in raw/ that has been processed -->
<!-- Format: - [filename](../raw/filename.md) — YYYY-MM-DD | one-line summary -->

### Adapters (4 files)

- [adapters--claude_adapter.md](../raw/adapters--claude_adapter.md) — 2026-04-05 | Claude-specific drift corrections (explanation, preamble, runtime claims)
- [adapters--generic_adapter.md](../raw/adapters--generic_adapter.md) — 2026-04-05 | Shared execution layer across all hosts (command activation, grounding, intervention)
- [adapters--gpt_adapter.md](../raw/adapters--gpt_adapter.md) — 2026-04-05 | GPT-specific drift corrections (architecture summaries, simulation, development collaboration mode)
- [adapters--grok_adapter.md](../raw/adapters--grok_adapter.md) — 2026-04-05 | Grok-specific drift corrections (theatrical phrasing, schema drift, invented values)

### Builder (1 file)

- [builder--artifact_builder.md](../raw/builder--artifact_builder.md) — 2026-04-05 | Post-schema build execution stages for artifact-producing commands; Build Mode vs Portable Mode

### Commands (1 file)

- [commands--command_registry.md](../raw/commands--command_registry.md) — 2026-04-05 | Canonical command registry; public, developer, and legacy commands

### Governance (20 files)

- [governance--bridge_packet.md](../raw/governance--bridge_packet.md) — 2026-04-05 | Structured data contract between MCP host and InnerLight runtime
- [governance--command_skill_boundary.md](../raw/governance--command_skill_boundary.md) — 2026-04-05 | Skill definition for bridge packet; defines scope and authority
- [governance--context_discipline.md](../raw/governance--context_discipline.md) — 2026-04-05 | Context handling rules and discipline
- [governance--escalation_rules.md](../raw/governance--escalation_rules.md) — 2026-04-05 | Rules for escalating work through role chain
- [governance--execution_hooks.md](../raw/governance--execution_hooks.md) — 2026-04-05 | Execution lifecycle hooks and trigger points
- [governance--execution_layer_rules.md](../raw/governance--execution_layer_rules.md) — 2026-04-05 | Rules governing execution layer behavior
- [governance--execution_permissions.md](../raw/governance--execution_permissions.md) — 2026-04-05 | Permission rules for command and work item execution
- [governance--governance_router.md](../raw/governance--governance_router.md) — 2026-04-05 | Work queue routing, signal classification, and role chain sequencing
- [governance--outcome_boundary.md](../raw/governance--outcome_boundary.md) — 2026-04-05 | Boundary defining acceptable outcomes for work items
- [governance--queue_rules.md](../raw/governance--queue_rules.md) — 2026-04-05 | Rules for work queue selection and processing
- [governance--regression_tracker.md](../raw/governance--regression_tracker.md) — 2026-04-05 | Tracking and regression testing across system changes
- [governance--support_layer_rules.md](../raw/governance--support_layer_rules.md) — 2026-04-05 | Rules for support layer execution and responsibilities
- [governance--transport_boundary.md](../raw/governance--transport_boundary.md) — 2026-04-05 | Data transport boundaries and contract guarantees
- [governance--truth_boundary.md](../raw/governance--truth_boundary.md) — 2026-04-05 | Truth boundary definition and enforcement
- [governance--validation_authority.md](../raw/governance--validation_authority.md) — 2026-04-05 | Authority for validation and verification operations
- [governance--validation_layer_rules.md](../raw/governance--validation_layer_rules.md) — 2026-04-05 | Rules for validation layer execution
- [governance--work_queue_skill.md](../raw/governance--work_queue_skill.md) — 2026-04-05 | Skill definition for work queue processing
- [governance--pre_existence_admissibility_invariant.md](../raw/governance--pre_existence_admissibility_invariant.md) — 2026-04-05 | Pre-existence admissibility invariant (WQ-122): inadmissible state is unrepresentable; construction failure is the complete outcome
- [governance--global_state_classification_schema.md](../raw/governance--global_state_classification_schema.md) — 2026-04-05 | Global state classification schema (WQ-123): unified existence contract, CONSTRUCTABLE_CLASSES enumeration, per-state-class existence gating rules
- [governance--non_authoritative_elimination.md](../raw/governance--non_authoritative_elimination.md) — 2026-04-05 | Non-authoritative elimination (WQ-124): binary authority rule — influence-bearing state is constructable-authoritative or does not exist

### Host (1 file)

- [host--host_wrapper_spec.md](../raw/host--host_wrapper_spec.md) — 2026-04-05 | Pre-model routing and enforcement layer (pre-router, registry validator, schema binder, execution bridge, completion enforcer)

### Identity (3 files)

- [identity--IDENTITY.md](../raw/identity--IDENTITY.md) — 2026-04-05 | System identity: Orin Blade (listener and blade)
- [identity--SOUL.md](../raw/identity--SOUL.md) — 2026-04-05 | Foundational operating principles (signal-first, talking stick rule, truth edge + meaning surface)
- [identity--USER.md](../raw/identity--USER.md) — 2026-04-05 | User interface principles (tone, constraint, interaction style)

### Router (3 files)

- [router--command_router.md](../raw/router--command_router.md) — 2026-04-05 | Host-side routing layer for slash-prefixed commands; validation, dispatch, status model
- [router--command_router_implementation_brief.md](../raw/router--command_router_implementation_brief.md) — 2026-04-05 | Implementation guidance and acceptance tests for command router
- [router--conversation_mediation_contract.md](../raw/router--conversation_mediation_contract.md) — 2026-04-05 | Contract governing signal context mediation between router and model

### Schemas (23 files)

- [schemas--adapter_propagation_contract.md](../raw/schemas--adapter_propagation_contract.md) — 2026-04-05 | Contract for propagating adapter context and state
- [schemas--admitted_output_boundary.md](../raw/schemas--admitted_output_boundary.md) — 2026-04-05 | Boundary definition for admitted output structures
- [schemas--artifact_lifecycle.md](../raw/schemas--artifact_lifecycle.md) — 2026-04-05 | Lifecycle states and transitions for artifacts
- [schemas--authority_context_contract.md](../raw/schemas--authority_context_contract.md) — 2026-04-05 | Contract for authority context propagation
- [schemas--boundary_topology.md](../raw/schemas--boundary_topology.md) — 2026-04-05 | Topological relationships between system boundaries
- [schemas--bridge_packet_schema.md](../raw/schemas--bridge_packet_schema.md) — 2026-04-05 | Structured input/output contract for bridge packet
- [schemas--commit_attestation_schema_v0_1.md](../raw/schemas--commit_attestation_schema_v0_1.md) — 2026-04-05 | Attestation schema for commit verification
- [schemas--commit_bound_contract_v0_2.md](../raw/schemas--commit_bound_contract_v0_2.md) — 2026-04-05 | Bound contract for commit execution
- [schemas--drift_detection_contract.md](../raw/schemas--drift_detection_contract.md) — 2026-04-05 | Contract for detecting and reporting drift
- [schemas--host_capability_contract.md](../raw/schemas--host_capability_contract.md) — 2026-04-05 | Contract defining host capability exposure and guarantees
- [schemas--innerlight_schemas.md](../raw/schemas--innerlight_schemas.md) — 2026-04-05 | Structured output contracts for all registered commands (public, developer, legacy)
- [schemas--memory_event_schema.md](../raw/schemas--memory_event_schema.md) — 2026-04-05 | Schema for memory events and persistence
- [schemas--memory_separation_contract.md](../raw/schemas--memory_separation_contract.md) — 2026-04-05 | Contract governing memory tier separation
- [schemas--memory_tier_definitions.md](../raw/schemas--memory_tier_definitions.md) — 2026-04-05 | Definitions of memory tiers (T1-T4)
- [schemas--mutation_surface_registry.md](../raw/schemas--mutation_surface_registry.md) — 2026-04-05 | Registry of all mutation surfaces in the system
- [schemas--packaging_readiness_states.md](../raw/schemas--packaging_readiness_states.md) — 2026-04-05 | States and transitions for packaging readiness
- [schemas--runtime_terminology.md](../raw/schemas--runtime_terminology.md) — 2026-04-05 | Canonical terminology definitions for runtime
- [schemas--self_defense_assertions.md](../raw/schemas--self_defense_assertions.md) — 2026-04-05 | Self-defense assertions and enforcement rules
- [schemas--skill_schema.md](../raw/schemas--skill_schema.md) — 2026-04-05 | Schema definition for skills
- [schemas--state_transition_model.md](../raw/schemas--state_transition_model.md) — 2026-04-05 | State machines and transition models
- [schemas--time_model_contract.md](../raw/schemas--time_model_contract.md) — 2026-04-05 | Contract for time representation and handling
- [schemas--verification_contract.md](../raw/schemas--verification_contract.md) — 2026-04-05 | Contract for verification operations
- [schemas--verification_engine_interface.md](../raw/schemas--verification_engine_interface.md) — 2026-04-05 | Interface for verification engine operations
- [schemas--verification_parity_suite.md](../raw/schemas--verification_parity_suite.md) — 2026-04-05 | Verification suite for parity checking

### Themes (1 file)

- [themes--pdf_theme_reference.md](../raw/themes--pdf_theme_reference.md) — 2026-04-05 | Approved PDF theme modes (dark, minimal, classic) for `/client` artifacts

### Docs (14 files)

- [docs--INSTALL.md](../raw/docs--INSTALL.md) — 2026-04-05 | Drag-and-drop bootstrap setup for new project environments
- [docs--InnerLight_Claude_Handoff.md](../raw/docs--InnerLight_Claude_Handoff.md) — 2026-04-05 | Build specification for product behavior, runtime, IA, UI states, storage model
- [docs--NewRuntimePackager.md](../raw/docs--NewRuntimePackager.md) — 2026-04-05 | Distribution packager invocation for v1_gpt_runpack packaging
- [docs--SYSTEM_LAYERS.md](../raw/docs--SYSTEM_LAYERS.md) — 2026-04-05 | Four-layer architecture (canonical, runtime, distributions, docs) with authority ordering
- [docs--WORKQUE_ITEMS.md](../raw/docs--WORKQUE_ITEMS.md) — 2026-04-05 | Ticket writing guide for well-formed work queue items
- [docs--WorkItemTicket_Template.md](../raw/docs--WorkItemTicket_Template.md) — 2026-04-05 | Work item template with source, goal, tasks, files, success criteria, constraints, owner
- [docs--claude_runpack_spec.md](../raw/docs--claude_runpack_spec.md) — 2026-04-05 | Claude runpack specification including canonical layer, runtime layer, and Claude host shim
- [docs--grok_runpack_manifest.md](../raw/docs--grok_runpack_manifest.md) — 2026-04-05 | Grok runpack manifest with included shim files and explicit exclusions
- [docs--innerlight_one_sheet_shared_reality_and_batch_ingestion.md](../raw/docs--innerlight_one_sheet_shared_reality_and_batch_ingestion.md) — 2026-04-05 | Shared reality gate concept; prevent premature convergence before shared reality established
- [docs--innerlight_work_queue_tickets.md](../raw/docs--innerlight_work_queue_tickets.md) — 2026-04-05 | Decomposed work queue items (migrated to work_queue.md canonical source)
- [docs--maturity_map.md](../raw/docs--maturity_map.md) — 2026-04-05 | System maturity grid tracking spec, runtime, and authority across six key areas
- [docs--ownership_lane_validation_executive_summary.md](../raw/docs--ownership_lane_validation_executive_summary.md) — 2026-04-05 | Ownership validation results confirming deterministic lane routing
- [docs--ownership_lane_validation_full_results.md](../raw/docs--ownership_lane_validation_full_results.md) — 2026-04-05 | Full validation test results for five ownership lanes (Profile, Capability, Renderer, Build, Verifier)
- [docs--project_one_sheet.md](../raw/docs--project_one_sheet.md) — 2026-04-05 | InnerLight OS overview, system status, recent closures, open tickets, development workflow

### Handoff Packets (17 files)

- [handoff_packets--2026-03-22_add_comment_header_runtime_entrypoint_wired.md](../raw/handoff_packets--2026-03-22_add_comment_header_runtime_entrypoint_wired.md) — 2026-04-05 | Add comment header to runtime_entrypoint_wired.py
- [handoff_packets--2026-03-22_confirm_runtime_state_folder.md](../raw/handoff_packets--2026-03-22_confirm_runtime_state_folder.md) — 2026-04-05 | Confirm runtime_state folder as valid independent layer
- [handoff_packets--2026-03-22_grok_runtime_integration.md](../raw/handoff_packets--2026-03-22_grok_runtime_integration.md) — 2026-04-05 | Complete Grok host shim integration (implementation complete)
- [handoff_packets--2026-03-22_host_router_theme_compliance_exclusion.md](../raw/handoff_packets--2026-03-22_host_router_theme_compliance_exclusion.md) — 2026-04-05 | Declare exclusion rule for host_router_theme_compliance.py
- [handoff_packets--2026-03-22_host_router_theme_compliance_exclusion_routed.md](../raw/handoff_packets--2026-03-22_host_router_theme_compliance_exclusion_routed.md) — 2026-04-05 | Implement exclusion rule updates in SYSTEM_LAYERS.md
- [handoff_packets--2026-03-22_validate_runpack_exclusions.md](../raw/handoff_packets--2026-03-22_validate_runpack_exclusions.md) — 2026-04-05 | Validate runpack builds exclude all diagnostics and sweep files
- [handoff_packets--2026-03-23_add_exclusion_rule_host_router_theme_compliance.md](../raw/handoff_packets--2026-03-23_add_exclusion_rule_host_router_theme_compliance.md) — 2026-04-05 | Define canonical exclusion rule for theme compliance validation sweep
- [handoff_packets--2026-03-23_align_runtime_output_schema.md](../raw/handoff_packets--2026-03-23_align_runtime_output_schema.md) — 2026-04-05 | Close /runtime schema alignment as already resolved
- [handoff_packets--2026-03-23_attempt_package_missing_required_file.md](../raw/handoff_packets--2026-03-23_attempt_package_missing_required_file.md) — 2026-04-05 | Validate distribution-packager halts on missing required file
- [handoff_packets--2026-03-23_execute_live_multi_role_chain.md](../raw/handoff_packets--2026-03-23_execute_live_multi_role_chain.md) — 2026-04-05 | Execute multi-role chain with grok RUNTIME_ROOT fix as driving unit
- [handoff_packets--2026-03-23_fix_runtime_root_grok_host_wrapper.md](../raw/handoff_packets--2026-03-23_fix_runtime_root_grok_host_wrapper.md) — 2026-04-05 | Correct RUNTIME_ROOT in grok_host_wrapper.py to enable command routing
- [handoff_packets--2026-03-23_force_rtk_path.md](../raw/handoff_packets--2026-03-23_force_rtk_path.md) — 2026-04-05 | Create bounded validation scenario triggering runtime-truth-keeper execution
- [handoff_packets--2026-03-23_runtime_state_layer_decision.md](../raw/handoff_packets--2026-03-23_runtime_state_layer_decision.md) — 2026-04-05 | Declare runtime_state as fifth root-level layer with purpose and lifecycle
- [handoff_packets--2026-03-23_validate_grok_host_shim_integration.md](../raw/handoff_packets--2026-03-23_validate_grok_host_shim_integration.md) — 2026-04-05 | Validate Grok host shim against five integration verification checks
- [handoff_packets--2026-03-27_identity_context_loader.md](../raw/handoff_packets--2026-03-27_identity_context_loader.md) — 2026-04-05 | Load and inject canonical identity context into runtime
- [handoff_packets--2026-03-27_lock_core_identity_foundation.md](../raw/handoff_packets--2026-03-27_lock_core_identity_foundation.md) — 2026-04-05 | Create and lock three identity files (SOUL, IDENTITY, USER)
- [handoff_packets--architect_command_classification_boundaries.md](../raw/handoff_packets--architect_command_classification_boundaries.md) — 2026-04-05 | Define structural decisions for command classification, multiline routing, and /client readiness

### PDF Documents (1 file)

- [pdf--InnerLight_OS_Final_Full_With_Boundary_v2.md](../raw/pdf--InnerLight_OS_Final_Full_With_Boundary_v2.md) — 2026-04-05 | Verification-constrained execution runtime whitepaper

### Whitepaper (2 files)

- [InnerLight_OS_Whitepaper_v4.md](../raw/InnerLight_OS_Whitepaper_v4.md) — 2026-04-05 | Whitepaper v4: governance extension, pre-existence admissibility, global state classification, non-authoritative elimination, queue ingestion gate, 336 passing tests, all 45 WQ tickets closed
- [InnerLight_OS_Whitepaper_v4_with_response.md](../raw/InnerLight_OS_Whitepaper_v4_with_response.md) — 2026-04-05 | Whitepaper v4 content plus first-person runtime reflection on governance contracts; operational status complete

---

## Summary

Total files ingested: **94**

Organized by subfolder:

- Adapters: 4
- Builder: 1
- Commands: 1
- Governance: 20
- Host: 1
- Identity: 3
- Router: 3
- Schemas: 23
- Themes: 1
- Docs: 14
- Handoff Packets: 17
- Whitepaper: 2
- PDF: 1
- (Docs additional): InnerLight_Claude_Handoff + NewRuntimePackager (counted in Docs above, now with dedicated concept pages)

Wiki pages created:

- Concepts: 23 pages (9 original + 8 new from docs + 1 admissibility + 1 whitepaper-v4-response + 1 claude-handoff + 1 new-runtime-packager + expanded schemas)
- Handoffs: 17 pages (one per handoff packet)
