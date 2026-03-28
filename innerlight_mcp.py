from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastmcp import FastMCP

# Point this at the real InnerLight runtime root
INNERLIGHT_ROOT = (
    Path("/Users/felixmontanez/Desktop/innerlight_v_next/").expanduser().resolve()
)

# Use the same host identity you've already been testing
INNERLIGHT_HOST = os.environ.get("INNERLIGHT_HOST", "gpt")

mcp = FastMCP(
    name="InnerLight",
    instructions=(
        "InnerLight runtime bridge. "
        "Provides real runtime command access for /runtime, /verify, /debug, /memory, /trace, /profile and /client."
    ),
)


def run_innerlight_command(command_text: str) -> dict[str, Any]:
    exact_allowed = {"/runtime", "/verify", "/debug", "/memory", "/trace"}
    prefix_allowed = {
        "/client",
        "/profile",
    }
    cmd_root = command_text.strip().split()[0] if command_text.strip() else ""
    if command_text not in exact_allowed and cmd_root not in prefix_allowed:
        return {
            "ok": False,
            "error_type": "invalid_tool_input",
            "message": (
                f"Only allowlisted commands are permitted. "
                f"Exact: {sorted(exact_allowed)}. Prefix-allowed: {sorted(prefix_allowed)}."
            ),
        }

    bootstrap = INNERLIGHT_ROOT / "innerlight_bootstrap.py"
    if not bootstrap.exists():
        return {
            "ok": False,
            "error_type": "bootstrap_missing",
            "message": f"innerlight_bootstrap.py not found at {bootstrap}",
        }

    env = os.environ.copy()
    env["INNERLIGHT_SURFACE"] = env.get("INNERLIGHT_SURFACE", "mcp")

    try:
        result = subprocess.run(
            [
                sys.executable,
                str(bootstrap),
                "--host",
                INNERLIGHT_HOST,
                command_text,
            ],
            cwd=str(INNERLIGHT_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
            env=env,
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "ok": False,
            "error_type": "runtime_timeout",
            "message": "InnerLight command timed out.",
            "timeout_seconds": 60,
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
        }
    except Exception as exc:
        return {
            "ok": False,
            "error_type": "runtime_execution_failure",
            "message": str(exc),
        }

    timestamp_utc = datetime.now(timezone.utc).isoformat()

    if result.returncode != 0:
        return {
            "ok": False,
            "error_type": "runtime_execution_failure",
            "message": "InnerLight returned a non-zero exit code.",
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "timestamp_utc": timestamp_utc,
            "runtime_host": INNERLIGHT_HOST,
            "source": "innerlight_runtime",
        }

    return {
        "ok": True,
        "command": command_text,
        "status": "executed",
        "raw_output": result.stdout,
        "timestamp_utc": timestamp_utc,
        "runtime_host": INNERLIGHT_HOST,
        "source": "innerlight_runtime",
    }


def parse_execution_proof(raw_output: str) -> dict[str, str] | None:
    marker = "execution_proof:"
    if marker not in raw_output:
        return None

    lines = raw_output.splitlines()
    proof_started = False
    proof: dict[str, str] = {}

    for line in lines:
        if line.strip() == marker:
            proof_started = True
            continue

        if not proof_started:
            continue

        # Expect indented key: value lines
        if not line.startswith("  "):
            break

        stripped = line.strip()
        if ": " not in stripped:
            continue

        key, value = stripped.split(": ", 1)
        proof[key] = value

    return proof or None


@mcp.tool()
def profile_run(slug: str, flags: str = "") -> dict[str, Any]:
    """Run /profile [slug] [flags] through the InnerLight runtime. Pass the target profile slug and optional flags such as '--save'."""
    slug = slug.strip()
    flags = flags.strip()

    if not slug:
        return {
            "ok": False,
            "error_type": "invalid_tool_input",
            "message": "slug is required — pass the target profile identifier (e.g. 'chelsea-schoonover')",
        }

    command = f"/profile {slug}"
    if flags:
        command = f"{command} {flags}"

    return run_innerlight_command(command)


@mcp.tool()
def memory_status() -> dict[str, Any]:
    """Run the real InnerLight /memory command."""
    return run_innerlight_command("/memory")


@mcp.tool()
def runtime_status() -> dict[str, Any]:
    """Run the real InnerLight /runtime command."""
    return run_innerlight_command("/runtime")


@mcp.tool()
def verify_runtime() -> dict[str, Any]:
    """Run the real InnerLight /verify command and surface execution proof when present."""
    result = run_innerlight_command("/verify")
    if result.get("ok") and isinstance(result.get("raw_output"), str):
        proof = parse_execution_proof(result["raw_output"])
        if proof:
            result["execution_proof"] = proof
    return result


@mcp.tool()
def debug_runtime() -> dict[str, Any]:
    """Run the real InnerLight /debug command."""
    return run_innerlight_command("/debug")


@mcp.tool()
def trace_runtime() -> dict[str, Any]:
    """Run the real InnerLight /trace command. Returns a bounded structural replay of the last decisive execution path."""
    return run_innerlight_command("/trace")


@mcp.tool()
def client_run(slug: str) -> dict[str, Any]:
    """Run /client [slug] through the InnerLight runtime. Pass the target profile slug as the argument (e.g. 'chelsea-schoonover')."""
    slug = slug.strip()
    if not slug:
        return {
            "ok": False,
            "error_type": "invalid_tool_input",
            "message": "slug is required — pass the target profile identifier (e.g. 'chelsea-schoonover')",
        }
    return run_innerlight_command(f"/client {slug}")


if __name__ == "__main__":
    print("Starting InnerLight MCP bridge on http://127.0.0.1:8000")
    mcp.run(transport="sse", host="127.0.0.1", port=8000)
