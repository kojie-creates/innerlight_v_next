#!/usr/bin/env python3
"""
InnerLight MCP server entrypoint.

WQ-045: Exposes InnerLight commands as MCP tools for use in external
agent orchestration workflows.

Architecture
------------
    MCP request
      ↓
    MCP mode gate       (mode set at server init — not caller-selectable)
      ↓
    MCP capability gate (is this command in the allowed surface?)
      ↓
    HostRouter.route()  (permission → skill → execution gate chain)
      ↓
    MCP response

Mode
----
    "default"  → PUBLIC_MCP_COMMANDS only
    "dev"      → PUBLIC_MCP_COMMANDS | DEV_MCP_COMMANDS

    Mode is fixed at server startup and cannot be changed by an MCP caller.
    This ensures external agents cannot widen their own access.

Usage
-----
    # Default mode (public surface only):
    python innerlight_mcp.py

    # Dev mode (adds diagnostic commands — server operator only):
    python innerlight_mcp.py --mode dev

    # Explicit runtime root:
    python innerlight_mcp.py --runtime-root /path/to/innerlight_v_next
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

# Project root is the directory containing this file.
_PROJECT_ROOT = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Command surface definition
# ---------------------------------------------------------------------------

# Public-safe surface: always exposed in any mode.
PUBLIC_MCP_COMMANDS: frozenset[str] = frozenset({
    "/profile",
    "/client",
    "/advice",
    "/reveal",
    "/help",
})

# Developer/diagnostic surface: only exposed in mode="dev".
# High-trust — requires explicit server-operator opt-in.
# Must never be implicit or caller-selectable.
DEV_MCP_COMMANDS: frozenset[str] = frozenset({
    "/debug",
    "/verify",
    "/memory",
    "/runtime",
    "/test",
    "/trace",
    "/remember",
})

# Descriptions sourced from canonical/commands/command_registry.md
_COMMAND_DESCRIPTIONS: dict[str, str] = {
    "/profile": "Load active runtime context from a profile artifact.",
    "/client":  "Generate client-ready artifact bundles.",
    "/advice":  "Provide structured InnerLight guidance.",
    "/reveal":  "Expose bounded runtime transparency permitted by policy.",
    "/help":    "Display available commands and usage guidance.",
    "/debug":    "Expose bounded structural diagnostics.",
    "/verify":   "Run the verification suite.",
    "/memory":   "Display recorded memory events from the persistent memory store.",
    "/runtime":  "Display runtime health and execution fingerprint.",
    "/test":     "Execute bounded system tests.",
    "/trace":    "Display a bounded structural replay of the last decisive execution path.",
    "/remember": "Extract and persist a durable semantic fact to the persistent context layer (Tier 4).",
}


# ---------------------------------------------------------------------------
# Core server class (MCP-library-independent)
# ---------------------------------------------------------------------------

class InnerLightMCPServer:
    """
    InnerLight MCP server.

    Mode is fixed at init time. MCP callers cannot change mode per-request.
    Each request receives a fresh HostRouter to prevent cross-request
    AppState leakage.

    Args:
        mode:         "default" exposes only public commands.
                      "dev"     additionally exposes diagnostic commands.
        runtime_root: Path to InnerLight project root. Defaults to the
                      directory containing this file.
    """

    VALID_MODES: frozenset[str] = frozenset({"default", "dev"})

    def __init__(
        self,
        mode: str = "default",
        runtime_root: str | Path | None = None,
    ) -> None:
        if mode not in self.VALID_MODES:
            raise ValueError(
                f"Invalid mode {mode!r}. Must be one of: "
                f"{sorted(self.VALID_MODES)}"
            )

        self.mode: str = mode
        self.runtime_root: Path = (
            Path(runtime_root) if runtime_root else _PROJECT_ROOT
        )

        # Effective surface computed once at init — immutable for the
        # lifetime of this server instance.
        if mode == "dev":
            self._allowed_commands: frozenset[str] = (
                PUBLIC_MCP_COMMANDS | DEV_MCP_COMMANDS
            )
        else:
            self._allowed_commands = PUBLIC_MCP_COMMANDS

    # ------------------------------------------------------------------
    # MCP tool schema helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _tool_name(command: str) -> str:
        """Convert /command slug to MCP tool name (strips leading slash)."""
        return command.lstrip("/")

    def get_tool_schemas(self) -> list[dict]:
        """
        Return MCP tool schema dicts for all commands in the effective surface.

        Each entry has: name, description, inputSchema.
        Sorted by name for deterministic output.
        """
        tools = []
        for cmd in sorted(self._allowed_commands):
            tools.append({
                "name": self._tool_name(cmd),
                "description": _COMMAND_DESCRIPTIONS.get(
                    cmd, f"InnerLight {cmd} command."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "args": {
                            "type": "string",
                            "description": (
                                "Optional arguments to pass to the command."
                            ),
                        }
                    },
                    "required": [],
                },
            })
        return tools

    # ------------------------------------------------------------------
    # Request dispatch
    # ------------------------------------------------------------------

    def dispatch(self, tool_name: str, arguments: dict) -> str:
        """
        Dispatch an MCP tool call through the InnerLight gate chain.

        Steps:
          1. Validate tool_name against effective allowed surface
             (MCP capability gate — runs before HostRouter).
          2. Construct raw command string from tool_name + optional args.
          3. Create a fresh HostRouter (no cross-request state).
          4. Route through the full gate chain:
             permission_check → _skill_dispatch_hook → execution.
          5. Return RouteResult.response_text.

        Args:
            tool_name:  MCP tool name (without leading slash).
            arguments:  MCP tool arguments dict.
                        Supports optional "args" string.

        Returns:
            Response text from HostRouter, or empty string if none.

        Raises:
            PermissionError: tool_name not in the effective allowed surface.
            RuntimeError:    HostRouter could not be initialized.
        """
        command = f"/{tool_name}"

        # MCP capability gate — must run before any HostRouter access.
        if command not in self._allowed_commands:
            raise PermissionError(
                f"mcp_capability_gate_blocked — '{command}' is not in the "
                f"allowed surface for mode={self.mode!r}. "
                f"Allowed: {sorted(self._allowed_commands)}"
            )

        # Build raw command string from tool_name + optional args.
        args_text = str(arguments.get("args", "")).strip()
        raw_input = (
            f"{command} {args_text}".strip() if args_text else command
        )

        # Fresh HostRouter per request — no cross-request AppState leakage.
        router = _build_router(self.runtime_root)

        # Route through the full gate chain.
        result = router.route(raw_input)

        return result.response_text or ""


# ---------------------------------------------------------------------------
# HostRouter factory
# ---------------------------------------------------------------------------

def _build_router(runtime_root: Path):
    """
    Construct a fresh HostRouter for a single MCP request.

    Import is deferred to avoid loading the full runtime at module import
    time (allows innerlight_mcp.py to be imported for testing without
    triggering runtime init side effects).
    """
    try:
        from runtime.router.host_router import HostRouter
    except ImportError:
        # Running from outside the project root — add it to sys.path.
        sys.path.insert(0, str(runtime_root))
        from runtime.router.host_router import HostRouter  # type: ignore[import]

    return HostRouter(runtime_root=runtime_root)


# ---------------------------------------------------------------------------
# MCP SDK runner (requires the `mcp` package)
# ---------------------------------------------------------------------------

async def _run_mcp_server(server: InnerLightMCPServer) -> None:
    """
    Start the MCP server using the mcp SDK stdio transport.

    Requires: pip install mcp
    """
    try:
        from mcp.server import Server
        from mcp.server.stdio import stdio_server
        import mcp.types as types
    except ImportError as exc:
        print(
            f"ERROR: mcp package not available.\n"
            f"Install with: pip install mcp\n{exc}",
            file=sys.stderr,
        )
        sys.exit(1)

    mcp_server = Server("innerlight")

    @mcp_server.list_tools()
    async def list_tools() -> list[types.Tool]:
        return [
            types.Tool(
                name=schema["name"],
                description=schema["description"],
                inputSchema=schema["inputSchema"],
            )
            for schema in server.get_tool_schemas()
        ]

    @mcp_server.call_tool()
    async def call_tool(
        name: str,
        arguments: dict,
    ) -> list[types.TextContent]:
        try:
            response_text = server.dispatch(
                tool_name=name, arguments=arguments
            )
        except PermissionError as exc:
            response_text = f"blocked: {exc}"
        except Exception as exc:  # noqa: BLE001
            response_text = f"error: {exc}"

        return [types.TextContent(type="text", text=response_text)]

    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options(),
        )


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="innerlight_mcp",
        description="InnerLight MCP server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Modes:\n"
            f"  default  Public surface: "
            f"{', '.join(sorted(PUBLIC_MCP_COMMANDS))}\n"
            f"  dev      Public + diagnostic: "
            f"{', '.join(sorted(PUBLIC_MCP_COMMANDS | DEV_MCP_COMMANDS))}\n\n"
            "Note: mode is set at startup and cannot be changed by MCP callers.\n"
        ),
    )
    parser.add_argument(
        "--mode",
        choices=["default", "dev"],
        default="default",
        help=(
            "Server mode. Controls the exposed command surface. "
            "Dev mode adds diagnostic commands. Default: default."
        ),
    )
    parser.add_argument(
        "--runtime-root",
        default=None,
        metavar="PATH",
        help=(
            "Path to InnerLight project root. "
            "Defaults to directory of this file."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    runtime_root = (
        Path(args.runtime_root) if args.runtime_root else _PROJECT_ROOT
    )
    server = InnerLightMCPServer(mode=args.mode, runtime_root=runtime_root)

    print(
        f"InnerLight MCP server — mode={server.mode!r} | "
        f"surface={sorted(server._allowed_commands)}",
        file=sys.stderr,
    )

    asyncio.run(_run_mcp_server(server))


if __name__ == "__main__":
    main()
