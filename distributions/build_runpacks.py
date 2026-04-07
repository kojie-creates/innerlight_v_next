#!/usr/bin/env python3
"""
build_runpacks.py -- Automate runpack sync from source using distribution manifests.

Invocation:
    python distributions/build_runpacks.py          # from innerlight_v_next/
    python distributions/build_runpacks.py --dry-run # preview without writing
    python distributions/build_runpacks.py --diff    # show byte-diff against current runpack state
    python distributions/build_runpacks.py --pack v1_claude_runpack  # single runpack

Reads each manifest in distributions/manifests/, resolves source files from the
project root (innerlight_v_next/), and copies them to the corresponding runpack
directory under distributions/runpacks/.

Exit codes:
    0 -- all runpacks built successfully
    1 -- one or more source files missing (names printed to stderr)
    2 -- manifest parse error
"""

import argparse
import filecmp
import os
import re
import shutil
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent  # innerlight_v_next/
MANIFESTS_DIR = SCRIPT_DIR / "manifests"
RUNPACKS_DIR = SCRIPT_DIR / "runpacks"

# Manifests that are actual runpack definitions (exclude README, reports, etc.)
MANIFEST_SUFFIX_PATTERN = re.compile(r"^(claude|gpt|grok)_runpack_v\d+\.md$")

# ---------------------------------------------------------------------------
# Manifest parser
# ---------------------------------------------------------------------------


def parse_manifest(manifest_path: Path) -> dict:
    """Parse a runpack manifest markdown file.

    Returns dict with keys:
        package_name: str
        target_host: str
        layout: 'hierarchical' | 'flat'
        files: list[str]          -- relative paths from project root
        bootstrap_at_root: bool   -- whether innerlight_bootstrap.py goes at runpack root
    """
    text = manifest_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    result = {
        "package_name": None,
        "target_host": None,
        "layout": "hierarchical",
        "files": [],
        "bootstrap_at_root": False,
    }

    # Detect layout
    for line in lines:
        if "flat single-directory" in line.lower():
            result["layout"] = "flat"
            break

    # Extract package_name and target_host
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- package_name:"):
            result["package_name"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("- target_host:"):
            result["target_host"] = stripped.split(":", 1)[1].strip()

    # Check for bootstrap-at-root rule
    for line in lines:
        if "innerlight_bootstrap.py must be placed at the runpack root" in line:
            result["bootstrap_at_root"] = True
            break

    # Extract file entries: lines starting with "- " followed by a path
    # that contains a "/" and ends with .py or .md
    file_pattern = re.compile(
        r"^\s*-\s+((?:canonical|runtime)/\S+\.(?:py|md))\s*$"
    )
    for line in lines:
        m = file_pattern.match(line)
        if m:
            result["files"].append(m.group(1))

    if not result["package_name"]:
        raise ValueError(f"No package_name found in {manifest_path.name}")
    if not result["target_host"]:
        raise ValueError(f"No target_host found in {manifest_path.name}")

    return result


# ---------------------------------------------------------------------------
# __init__.py management
# ---------------------------------------------------------------------------


def collect_init_py_dirs(file_list: list[str]) -> set[str]:
    """Given manifest file paths, return set of runtime/ subdirectory prefixes
    that need __init__.py files (every intermediate directory)."""
    dirs = set()
    for f in file_list:
        if not f.startswith("runtime/"):
            continue
        parts = Path(f).parts
        # Build every intermediate: runtime/, runtime/entry/, etc.
        for i in range(1, len(parts)):  # skip the filename itself
            d = "/".join(parts[:i])
            if d.startswith("runtime"):
                dirs.add(d)
    return dirs


def collect_host_shim_init_dirs(manifest: dict) -> set[str]:
    """Collect __init__.py directories for host_shims that have no .py files
    but still need __init__.py (empty shim packages like gemini/, llama/)."""
    all_hosts = ["claude", "gemini", "gpt", "grok", "llama"]
    dirs = set()
    dirs.add("runtime/host_shims")
    for host in all_hosts:
        dirs.add(f"runtime/host_shims/{host}")
    return dirs


# ---------------------------------------------------------------------------
# Build logic
# ---------------------------------------------------------------------------


def build_hierarchical(manifest: dict, dry_run: bool = False) -> list[str]:
    """Build a hierarchical runpack. Returns list of errors (empty = success)."""
    errors = []
    package_name = manifest["package_name"]
    runpack_dir = RUNPACKS_DIR / package_name

    if not runpack_dir.exists():
        if dry_run:
            print(f"  [dry-run] Would create {runpack_dir}")
        else:
            runpack_dir.mkdir(parents=True, exist_ok=True)

    # Copy each manifest file
    for rel_path in manifest["files"]:
        src = PROJECT_ROOT / rel_path
        dst = runpack_dir / rel_path

        if not src.exists():
            errors.append(f"MISSING: {rel_path} (source: {src})")
            continue

        if dry_run:
            print(f"  [dry-run] {rel_path}")
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dst))

    # Bootstrap at root
    if manifest["bootstrap_at_root"]:
        src = PROJECT_ROOT / "innerlight_bootstrap.py"
        dst = runpack_dir / "innerlight_bootstrap.py"
        if not src.exists():
            errors.append("MISSING: innerlight_bootstrap.py (root)")
        elif dry_run:
            print("  [dry-run] innerlight_bootstrap.py -> runpack root")
        else:
            shutil.copy2(str(src), str(dst))

    # __init__.py files
    init_dirs = collect_init_py_dirs(manifest["files"])
    shim_dirs = collect_host_shim_init_dirs(manifest)
    all_init_dirs = init_dirs | shim_dirs

    for d in sorted(all_init_dirs):
        src_init = PROJECT_ROOT / d / "__init__.py"
        dst_init = runpack_dir / d / "__init__.py"

        if dry_run:
            print(f"  [dry-run] {d}/__init__.py")
            continue

        dst_init.parent.mkdir(parents=True, exist_ok=True)
        if src_init.exists():
            shutil.copy2(str(src_init), str(dst_init))
        else:
            # Create empty __init__.py if source doesn't have one
            dst_init.write_bytes(b"")

    return errors


def build_flat(manifest: dict, dry_run: bool = False) -> list[str]:
    """Build a flat runpack (single directory, no subdirectories).
    Returns list of errors."""
    errors = []
    package_name = manifest["package_name"]
    runpack_dir = RUNPACKS_DIR / package_name

    if not runpack_dir.exists():
        if dry_run:
            print(f"  [dry-run] Would create {runpack_dir}")
        else:
            runpack_dir.mkdir(parents=True, exist_ok=True)

    seen_names = {}
    for rel_path in manifest["files"]:
        src = PROJECT_ROOT / rel_path
        filename = Path(rel_path).name

        if not src.exists():
            errors.append(f"MISSING: {rel_path} (source: {src})")
            continue

        if filename in seen_names:
            errors.append(
                f"COLLISION: {filename} from {rel_path} "
                f"conflicts with {seen_names[filename]}"
            )
            continue

        seen_names[filename] = rel_path
        dst = runpack_dir / filename

        if dry_run:
            print(f"  [dry-run] {rel_path} -> {filename}")
            continue

        shutil.copy2(str(src), str(dst))

    return errors


# ---------------------------------------------------------------------------
# Diff logic
# ---------------------------------------------------------------------------


def diff_runpack(manifest: dict) -> list[str]:
    """Compare source files against current runpack state.
    Returns list of differences (empty = byte-identical)."""
    diffs = []
    package_name = manifest["package_name"]
    runpack_dir = RUNPACKS_DIR / package_name

    if not runpack_dir.exists():
        diffs.append(f"Runpack directory does not exist: {runpack_dir}")
        return diffs

    is_flat = manifest["layout"] == "flat"

    for rel_path in manifest["files"]:
        src = PROJECT_ROOT / rel_path
        if is_flat:
            dst = runpack_dir / Path(rel_path).name
        else:
            dst = runpack_dir / rel_path

        if not src.exists():
            diffs.append(f"MISSING SOURCE: {rel_path}")
            continue
        if not dst.exists():
            diffs.append(f"MISSING IN RUNPACK: {rel_path}")
            continue
        if not filecmp.cmp(str(src), str(dst), shallow=False):
            diffs.append(f"DIFFERS: {rel_path}")

    # Check bootstrap at root
    if manifest.get("bootstrap_at_root") and not is_flat:
        src = PROJECT_ROOT / "innerlight_bootstrap.py"
        dst = runpack_dir / "innerlight_bootstrap.py"
        if src.exists() and dst.exists():
            if not filecmp.cmp(str(src), str(dst), shallow=False):
                diffs.append("DIFFERS: innerlight_bootstrap.py (root)")
        elif not dst.exists():
            diffs.append("MISSING IN RUNPACK: innerlight_bootstrap.py (root)")

    return diffs


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="Build runpacks from distribution manifests."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview files that would be copied without writing.",
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Show differences between source and current runpack state.",
    )
    parser.add_argument(
        "--pack",
        type=str,
        default=None,
        help="Build only the named runpack (e.g., v1_claude_runpack).",
    )
    args = parser.parse_args()

    # Discover manifests
    manifests = []
    for f in sorted(MANIFESTS_DIR.iterdir()):
        if MANIFEST_SUFFIX_PATTERN.match(f.name):
            manifests.append(f)

    if not manifests:
        print("ERROR: No runpack manifests found in", MANIFESTS_DIR, file=sys.stderr)
        sys.exit(2)

    all_errors = []

    for mpath in manifests:
        try:
            manifest = parse_manifest(mpath)
        except ValueError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            sys.exit(2)

        if args.pack and manifest["package_name"] != args.pack:
            continue

        print(f"--- {manifest['package_name']} ({mpath.name}) ---")

        if args.diff:
            diffs = diff_runpack(manifest)
            if diffs:
                for d in diffs:
                    print(f"  {d}")
            else:
                print("  Byte-identical to source.")
            continue

        if manifest["layout"] == "flat":
            errors = build_flat(manifest, dry_run=args.dry_run)
        else:
            errors = build_hierarchical(manifest, dry_run=args.dry_run)

        if errors:
            for e in errors:
                print(f"  {e}", file=sys.stderr)
            all_errors.extend(errors)
        else:
            action = "Would sync" if args.dry_run else "Synced"
            count = len(manifest["files"])
            extra = " + bootstrap + __init__.py files" if manifest["bootstrap_at_root"] else ""
            print(f"  {action} {count} files{extra}.")

    if all_errors:
        print(
            f"\nFAILED: {len(all_errors)} error(s). See above.",
            file=sys.stderr,
        )
        sys.exit(1)

    if not args.diff:
        print("\nDone.")


if __name__ == "__main__":
    main()
