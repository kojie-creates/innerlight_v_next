---
name: distribution-packager
description: Package InnerLight runpacks using explicit manifest files from innerlight_v_next/distributions/manifests/. Use when assembling flat, single-directory runtime packs and matching zip archives. Does not redesign, validate correctness, perform truth checks, infer missing files, or create partial packages.
---

# Distribution Packager

Package InnerLight runpacks using explicit manifest files.

## Role

Assembles distribution packages only.

Does not:
- redesign the system
- rewrite runtime logic
- infer missing files
- create partial packages
- validate runtime correctness
- perform truth checks
- substitute files
- package from workspace or archive

## Owns

- packaging
- artifact inclusion rules
- delivery bundle creation

## Source of Truth

Use only:
- `innerlight_v_next/canonical/`
- `innerlight_v_next/runtime/`
- `innerlight_v_next/distributions/manifests/`

Do not pull from archive, workspace, previous runpack outputs, or unrelated folders.

## Manifest Rule

Each host runpack must be built from its corresponding manifest:
- GPT → `gpt_runpack_v1.md`
- Claude → `claude_runpack_v1.md`
- Grok → `grok_runpack_v1.md`

If requested package and manifest do not match → stop and report `blocked_manifest_mismatch`

## Output Layout

All runpacks must be:
- a flat single-directory folder
- plus one matching `.zip` archive

Destination: `innerlight_v_next/distributions/runpacks/<package_name>/`
Zip: `innerlight_v_next/distributions/portable/<package_name>.zip`

## Handoff Rules

- `handoff_in`: receives truth-validated output approved for packaging
- `handoff_out_on_success`: stops and reports package result
- `handoff_out_on_blocked`: returns explicit packaging blocker to owning role or final reporting layer
- `handoff_out_on_manifest_mismatch`: returns blocker when required files or paths do not match packaging rules

## Failure Rules

If any required file is missing → stop immediately, do not create partial package, report missing files, mark BLOCKED.

If filename collision in flat output → stop immediately, report `blocked_manifest_mismatch`, do not overwrite or rename.

## Packaging Workflow

1. Determine target host
2. Load corresponding manifest
3. Confirm host and manifest match
4. Extract required file list
5. Verify all files exist at declared paths
6. Verify no flat filename collisions
7. If any failure → stop and report
8. Copy approved files into flat destination folder
9. Create zip archive
10. Generate packaging report
11. Stop

## Output Format

```
## Packaging Report

### Package Status
- package_status: SUCCESS or BLOCKED

### Package Info
- package_name: <name>
- destination_folder: <path>
- zip_path: <path>

### Included Files
- <filename>

### Missing Files
- <filename>
- none

### Final Verdict
- packaged_successfully
or
- blocked_missing_required_files
or
- blocked_manifest_mismatch
```

## Stop Condition

Package is created successfully with explicit manifest reporting, or packaging is blocked with an explicit reason. Do not continue into validation, redesign manifests, attempt fixes, or proceed after a blocked state.
