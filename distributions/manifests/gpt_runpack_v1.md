# InnerLight Runpack Manifest v1

## Purpose

Define the exact source manifest for a hierarchical Python package runtime pack.

## Packaging rules

- Use source paths only for verification and file collection.
- Final packaged output preserves the hierarchical package structure: canonical/ and runtime/ subdirectories are retained in the runpack root.
- The runtime/ directory must be a valid Python package tree with __init__.py files present at every level.
- innerlight_bootstrap.py must be placed at the runpack root, not inside runtime/.
- innerlight_bootstrap.py at the runpack root is the working MCP entry point. runtime/entry/innerlight_bootstrap.py is an intentional copy kept inside the package tree for completeness. Both are required.
- __init__.py files are structural package requirements and are not individually enumerated in this manifest. Their presence at every runtime/ subdirectory level is required.
- Stop immediately on any missing required file.
- Do not rename files silently.
- Do not include workspace, archive, older runpack outputs, or unrelated experiments.

## Shared core — canonical

- canonical/commands/command_registry.md
- canonical/schemas/innerlight_schemas.md
- canonical/adapters/generic_adapter.md
- canonical/builder/artifact_builder.md
- canonical/host/host_wrapper_spec.md
- canonical/themes/pdf_theme_reference.md

## Shared core — runtime

- runtime/entry/runtime_entrypoint_wired.py
- runtime/entry/execution_proof.py
- runtime/entry/innerlight_bootstrap.py
- runtime/router/host_router.py
- runtime/router/conversation_mediator.py
- runtime/state/runtime_bootstrap.py
- runtime/diagnostics/host_environment.py
- runtime/build/render_client_package.py
- runtime/diagnostics/handoff_packet.py
- runtime/diagnostics/delta_handoff.py
- runtime/resolution/profile_resolver.py
- runtime/diagnostics/friction_mapper.py
- runtime/agents/active_agent_mapper.py
- runtime/agents/profile_resolver_agent.py
- runtime/agents/build_orchestrator_agent.py
- runtime/agents/capability_handoff_agent.py
- runtime/agents/verifier_agent.py
- runtime/agents/renderer_theme_guardian_agent.py
- runtime/signal/signal_engine.py
- runtime/providers/registry.py
- runtime/providers/policy.py
- runtime/identity/identity_loader.py
- runtime/memory/memory_store.py

## Authority-only (package-required)

- canonical/router/conversation_mediation_contract.md

## Output layout

Hierarchical package structure: runpack root contains innerlight_bootstrap.py, canonical/ subdirectory, and runtime/ subdirectory as a valid Python package tree.

## Excluded by default

- workspace/\*\*
- archive/\*\*
- distributions/\*\*
- deprecated shims
- legacy response guards
- unrelated experiments
- docs unless explicitly requested

## Package

- package_name: v1_gpt_runpack
- target_host: gpt

## Host-specific overlay

- canonical/adapters/gpt_adapter.md
- runtime/host_shims/gpt/gpt_host_wrapper.py
- runtime/host_shims/gpt/gpt_kernel_state.py
- runtime/host_shims/gpt/gpt_runtime_append.py
- runtime/host_shims/gpt/gpt_runtime_snapshot.py
- runtime/host_shims/gpt/gpt_artifact_handoff.py

## Host purity rule

Do not include Claude or Grok adapters or host-shim files.

## Final verdict values

- packaged_successfully
- blocked_missing_required_files
- blocked_manifest_mismatch
