---
authority: derived
source: raw/governance--governance_router.md, raw/governance--bridge_packet.md, raw/governance--command_skill_boundary.md, raw/governance--context_discipline.md, raw/governance--escalation_rules.md, raw/governance--execution_hooks.md, raw/governance--execution_layer_rules.md, raw/governance--execution_permissions.md, raw/governance--outcome_boundary.md, raw/governance--queue_rules.md, raw/governance--regression_tracker.md, raw/governance--support_layer_rules.md, raw/governance--transport_boundary.md, raw/governance--truth_boundary.md, raw/governance--validation_authority.md, raw/governance--validation_layer_rules.md, raw/governance--work_queue_skill.md
last_updated: 2026-04-05
---

# Governance Overview

## Overview

Governance defines how work items are selected, classified, routed, and executed through the InnerLight system. It includes role routing, signal classification, work queue rules, execution permissions, and validation authority.

## Work Queue Authority

`work_queue.md` is the only authority for work item selection.

**Rules:**

- Select only the first item with `status: open`
- Process exactly one item per run
- Do not infer work from handoff packets, prior outputs, or prior runs
- Do not inspect `handoff_packets/` for item selection, status, or context

## Pre-Selection Check

Before classifying a work item, inspect current source-of-truth files:

- `work_queue.md`
- `role_handoff_schema.md`
- `role_descriptions.md`

If requested end state already satisfied in those files, route directly to Product Steward for closure.

Do not create new downstream role path for already-satisfied item.

## Signal Classification

Classify each work item using exactly one canonical signal name.

**Canonical signal names:**

- `implementation`
- `structural_design`
- `validation`
- `resolution`

**Rules:**

- Do not invent, derive, subclass, or vary signal names
- Disallowed variants: `implementation_task`, `implementation_normalization`, etc.
- Signal derived only from `work_queue.md`, `role_handoff_schema.md`, `role_descriptions.md`

## Routing Rules

After classification, produce bounded `role_handoff_schema` packet.

**Packet field requirements:**

- `signal`: canonical signal name only
- `primary_owner`: role that owns work based on classified signal
- `handoff_to`: must equal `primary_owner` for initial packet — no exceptions
- `supporting_roles`: roles that may assist but do not own
- `task_goal`: bounded description of requested end state
- `inputs`: source files and context required
- `constraints`: explicit limits on scope and execution
- `stop_condition`: when role's work is complete

**Rules:**

- `handoff_to` must exactly equal `primary_owner` in initial routing packet
- Do not set `handoff_to` to downstream role that would only receive work after current role completes
- Only currently executing role may produce new packet with new downstream `handoff_to`

## Execution Modes

Execution mode controls lifecycle depth:

- `full`: run full role chain to closure
- `lightweight`: continue through downstream `handoff_to` required by pass/fail flow, then stop after first decisive role completion, blocker, or final report with no required downstream handoff
- `silent`: follow lifecycle but suppress non-essential narration

## Already-Satisfied Routing

If first open item's requested end state already satisfied in current source-of-truth files:

- `primary_owner`: Product Steward
- `handoff_to`: Product Steward
- Do not create new downstream role path
- Do not reference, inspect, or mention existing handoff packets

## Role Chain Sequence

Standard role chain for unresolved work items:

1. Product Steward — classify and route
2. Architect — structural design when required
3. Engineering — implement scoped changes
4. QA Tester — validate implementation
5. Runtime Truth Keeper — confirm claims supported by evidence
6. Distribution Packager — package when packaging required

Not every item traverses full chain. Signal and stop conditions determine which roles active.

## Bridge Packet

Structured data contract between MCP host and InnerLight runtime.

**Scope:** Governs data exchange between MCP host layer and InnerLight runtime subprocess.

**Output contract includes fields:**

- `ok`
- `command`
- `status`
- `raw_output`
- Conditionally: `delivery_path`, `timestamp_utc`, `runtime_host`, `source`

**Authority:** `canonical/schemas/bridge_packet_schema.md`

## Key Relationships

- [Commands](commands.md) — governance routes work items; commands are runtime execution surface
- [Router](router.md) — command router dispatches commands; governance router dispatches work items
- [Schemas](schemas.md) — signal classification feeds into schema selection
- [Adapters](adapters.md) — adapters consume governance-routed work through commands

## Key Terms

- **Work queue**: Source of truth for work items; only first open item selected
- **Signal classification**: Canonical categorization of work type
- **Role handoff packet**: Structured handoff from one role to next in chain
- **Primary owner**: Role that owns specific work based on signal
- **Source-of-truth files**: work_queue.md, role_handoff_schema.md, role_descriptions.md
- **Pre-selection check**: Verify end state not already satisfied before creating new work
- **Execution mode**: Controls depth of role chain traversal (full, lightweight, silent)
- **Already-satisfied**: Work item's end state already present in source-of-truth files
