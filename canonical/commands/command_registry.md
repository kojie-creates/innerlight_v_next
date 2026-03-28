# InnerLight — Command Registry

Status: Canonical
Owner: InnerLight OS
Purpose: Single source of truth for the command surface.

## Public Commands

/profile
/client
/advice
/reveal
/help

### /profile
Load active runtime context from a profile artifact.

### /client
Generate client-ready artifact bundles.

### /advice
Provide structured InnerLight guidance.

### /reveal
Expose bounded runtime transparency permitted by policy.

### /help
Display available commands and usage guidance.

## Developer Commands

/runtime
/verify
/debug
/test
/memory
/trace

### /runtime
Display runtime health and execution fingerprint.

### /verify
Run the verification suite.

### /debug
Expose bounded structural diagnostics.

### /test
Execute bounded system tests.

### /memory
Display recorded memory events from the persistent memory store.

### /trace
Display a bounded structural replay of the last decisive execution path.

## Legacy Compatibility Commands

Deprecated and internal-only during migration:

/pipeline
/product
/strategy
/agents
/genome
/os
/reflect

Rules:
- Legacy commands are not part of the public surface.
- Legacy commands must not appear in public help output.
- Legacy commands may be removed after migration.

## Routing Modes

- Direct Answer Mode
- Public Command Mode
- Developer Command Mode
- Reflective Runtime Mode
- Legacy Compatibility Mode

## Authority Rules

- Only commands listed here are valid.
- Schemas must not introduce commands absent from this registry.
- Adapters must not invent, remove, or rename commands.
- New commands must be added here before any downstream file changes.
