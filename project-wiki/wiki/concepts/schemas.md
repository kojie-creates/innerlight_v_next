---
authority: derived
source: raw/schemas--innerlight_schemas.md
last_updated: 2026-04-05
---

# Schemas

## Overview

Schemas define the structured output contracts for all registered commands. They do not define commands; they follow the command registry and enforce output structure.

## Public Command Schemas

### /profile

Sections:

- Identity
- System Pattern
- Artifact Loops
- Friction
- Build Inputs (Inferred)
- Summary

**Rules:**
- Grounded in live signal
- Readable section headers
- No fixed identity labeling
- Stop cleanly when complete
- Infer build-ready fields when supported

**Build Inputs (Inferred) fields:**
- primary_use_case
- target_audience
- biggest_current_friction
- desired_outcome

### /client

Expected deliverables:

- profession_os.pdf
- agent_prompts/
- reflection.pdf

Packaging root: `artifacts/delivered/[slug]/`

Document sections:

- Identity
- Signal Analysis
- System Intervention
- Agent Support System
- Implementation Priorities
- System Signature

**Rules:**
- Client-facing only
- No internal system docs
- Packaging happens after generation
- First token after `/client` is target client identifier (not current speaker)
- Runs in build mode, not reflective mode
- Resolve existing profile-derived context for target first before missing-input validation
- Hydrate known fields from resolved `/profile` artifact first
- Run missing-input validation only on fields still unresolved
- Do not ask again for profession/role if already resolved from `/profile`
- Use third-person or neutral phrasing for missing client information

**System Intervention requirements:**
- Standard in every build
- Describe main tension, pain, or constraint detected
- Interpret why that tension matters
- Explain how InnerLight organizes relief/leverage/movement
- Name most relevant support agents/functions
- May define next-step direction only when signal confidence is high
- Use softer language (emerging tension, likely pressure) when signal confidence is lower
- Do not fabricate certainty

### /advice

Sections:

- Situation
- Signal
- Interpretation
- Possible Movement
- Suggested Experiment

**Rules:**
- Keep guidance advisory
- Keep experiments small and time-bounded
- No diagnosis, prediction, or identity assignment

### /reveal

Sections:

- Signal interpretation
- Active runtime lens
- Constraints
- Next-step reasoning summary

**Rules:**
- No chain-of-thought exposure
- Summary-level only

### /help

Sections:

- Available public commands
- Available developer commands (when relevant)
- Short descriptions
- Example usage

**Rules:**
- List only valid current commands
- Do not surface legacy commands publicly

## Developer Command Schemas

### /runtime

Required field order:

- INNERLIGHT RUNTIME (header)
- fingerprint
- build
- run_id
- model_host
- model_variant
- adapter
- timestamp
- kernel_profile
- runtime_loop
- verify_suite
- command_layer
- agent_topology
- orchestration_mode
- integrity_mode
- last_command
- last_status
- packaging_readiness
- execution_readiness
- persistent_facts_count
- persistence_state

Optional fields (when present, after required block):

- execution_mode
- active_agents
- runtime_stage
- context_state

### /verify

Default output: failures only

Failure fields:

- module
- issue
- expected
- observed
- correction

Pass output: `SYSTEM VERIFIED`

### /debug

Possible fields:

- fingerprint
- execution_mode
- process_agents
- active_agents
- runtime_stage
- context_state
- orchestration_status
- packaging_readiness
- execution_readiness

**Rules:**
- Structural visibility only
- No hidden chain-of-thought
- No full sensitive context dump
- process_agents: full roster regardless of activation
- active_agents: activation-filtered list from most recent command

### /test

Fields:

- test target
- execution result
- pass/fail status
- notes

**Rules:**
- Sandboxed behavior only
- Must not mutate runtime rules

### /memory

Fields:

- total_events
- events (list, most recent first, capped at 20)

Per-event fields:

- what
- when
- why
- who
- where
- how

**Rules:**
- Read-only
- Most recent events first
- Max 20 events
- Return clean empty state if no events
- Developer command only

### /trace

Sections:

- Ingress classification
- Command routing outcome
- Agent ownership
- Delivery routing state

**Rules:**
- Derived from last_event_state and last_handoff_packet only
- No new state collection
- No private reasoning, raw delta scores, or chain-of-thought
- No arguments accepted
- If no completed turn exists: `trace_available: false`
- Bounded to last decisive turn only
- Developer command only

### /remember

Fields:

- status (written | duplicate | blocked)
- fact_id (when written or duplicate)
- fact_count (total facts after operation)

**Rules:**
- Accepts freeform text argument
- status: written — fact was new
- status: duplicate — fact already present
- status: blocked — no fact text provided
- Never expose fact content in other command outputs
- Developer command only

## Developer Command Output Format

Console-style key:value pairs for compact diagnostics:

```
command: /<command_name>
status: <status_value>

<section>:
key: value
key: value
```

**Rules:**
- Use `key: value` pairs
- Avoid vertical key/value splitting
- Keep field names consistent with schema
- Include runtime fingerprint when applicable

## Key Relationships

- [Commands](commands.md) — schemas follow commands defined in registry
- [Adapters](adapters.md) — adapters enforce schema binding before model generation
- [Host Wrapper Spec](host.md) — wrapper binds schema before execution dispatch
- [Artifact Builder](builder.md) — `/client` execution flows through builder after schema generation

## Key Terms

- **Schema binding**: Locking command to output contract before model generation
- **Sectioned output**: Schema with readable headers (public commands)
- **Console output**: key:value pairs (developer commands)
- **Build mode**: `/client` executes in artifact-producing mode
- **Portable Mode**: Fallback when final artifacts cannot be created in current host
- **Signal confidence**: Strength of signal interpretation; scales intervention language
- **Missing-input validation**: Check for unresolved fields after profile hydration
