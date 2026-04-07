"""
WQ-188 -- Test coverage for distributions/build_runpacks.py

Tests exercise the build script via subprocess (CLI) and importable API.
No runpack contents are modified -- tests use --dry-run and --diff modes only.
"""

import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BUILD_SCRIPT = PROJECT_ROOT / "distributions" / "build_runpacks.py"


# --------------------------------------------------------------------------- #
# 1. File existence
# --------------------------------------------------------------------------- #


def test_build_script_exists():
    """build_runpacks.py must exist at distributions/build_runpacks.py."""
    assert BUILD_SCRIPT.exists(), f"Expected script at {BUILD_SCRIPT}"


# --------------------------------------------------------------------------- #
# 2. --dry-run mode
# --------------------------------------------------------------------------- #


def test_dry_run_exits_zero():
    """--dry-run must exit 0 and report file counts."""
    result = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT), "--dry-run"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )
    assert result.returncode == 0, (
        f"--dry-run exited {result.returncode}\n"
        f"stdout: {result.stdout}\nstderr: {result.stderr}"
    )
    # Script prints "Would sync N files" for each runpack
    assert "Would sync" in result.stdout, (
        f"Expected 'Would sync' in dry-run output.\nstdout: {result.stdout}"
    )
    # Should mention a numeric file count
    assert "files" in result.stdout


def test_dry_run_mentions_dry_run_tag():
    """--dry-run output lines should contain the [dry-run] marker."""
    result = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT), "--dry-run"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )
    assert "[dry-run]" in result.stdout


# --------------------------------------------------------------------------- #
# 3. --diff mode
# --------------------------------------------------------------------------- #


def test_diff_exits_zero():
    """--diff must exit 0 (informational, not a failure even if files differ)."""
    result = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT), "--diff"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )
    assert result.returncode == 0, (
        f"--diff exited {result.returncode}\n"
        f"stdout: {result.stdout}\nstderr: {result.stderr}"
    )


def test_diff_output_lists_runpacks():
    """--diff output should list at least one runpack header (--- name ---)."""
    result = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT), "--diff"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )
    # Each runpack header looks like "--- v1_claude_runpack (claude_runpack_v1.md) ---"
    assert "---" in result.stdout, (
        f"Expected runpack header lines in --diff output.\nstdout: {result.stdout}"
    )


# --------------------------------------------------------------------------- #
# 4. --pack filter (single runpack targeting)
# --------------------------------------------------------------------------- #


def test_dry_run_pack_filter():
    """--pack should limit output to the named runpack only."""
    result = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT), "--dry-run", "--pack", "v1_claude_runpack"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )
    assert result.returncode == 0
    assert "v1_claude_runpack" in result.stdout
    # Other runpacks should NOT appear
    assert "v1_gpt_runpack" not in result.stdout
    assert "v1_grok_runpack" not in result.stdout


# --------------------------------------------------------------------------- #
# 5. Importable API -- parse_manifest smoke test
# --------------------------------------------------------------------------- #


def test_parse_manifest_returns_expected_keys():
    """parse_manifest() should return a dict with the documented keys."""
    # Import from the build script
    sys.path.insert(0, str(BUILD_SCRIPT.parent))
    try:
        from build_runpacks import parse_manifest, MANIFESTS_DIR

        manifest_files = sorted(MANIFESTS_DIR.iterdir())
        # Pick the first real manifest
        target = None
        for f in manifest_files:
            if f.name.endswith("_runpack_v1.md"):
                target = f
                break
        assert target is not None, "No runpack manifest found"

        parsed = parse_manifest(target)
        assert "package_name" in parsed
        assert "target_host" in parsed
        assert "layout" in parsed
        assert "files" in parsed
        assert isinstance(parsed["files"], list)
        assert len(parsed["files"]) > 0, "Manifest should list at least one file"
    finally:
        sys.path.pop(0)


# --------------------------------------------------------------------------- #
# 6. Missing source detection (importable API)
# --------------------------------------------------------------------------- #


def test_build_hierarchical_reports_missing_source(tmp_path):
    """build_hierarchical should return errors for missing source files."""
    sys.path.insert(0, str(BUILD_SCRIPT.parent))
    try:
        from build_runpacks import build_hierarchical

        fake_manifest = {
            "package_name": "test_fake_pack",
            "target_host": "test",
            "layout": "hierarchical",
            "files": ["runtime/DOES_NOT_EXIST_test_sentinel.py"],
            "bootstrap_at_root": False,
        }
        errors = build_hierarchical(fake_manifest, dry_run=True)
        assert any("MISSING" in e for e in errors), (
            f"Expected MISSING error for nonexistent file, got: {errors}"
        )
    finally:
        sys.path.pop(0)
