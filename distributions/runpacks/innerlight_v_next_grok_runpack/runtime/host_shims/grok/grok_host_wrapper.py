# grok_host_wrapper.py
"""
Thin Grok host wrapper for InnerLight.

Responsibilities:
- enforce command ingress before normal conversation
- route slash-first turns into runtime_entrypoint_wired
- pass all returned assistant output through the Grok-specific response guard
- keep ingress and egress separated cleanly
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from ...entry.runtime_entrypoint_wired import handle_user_turn
from .response_guard import finalize_assistant_output

RUNTIME_ROOT = Path(__file__).resolve().parents[3]


def _runtime_files_present() -> bool:
    """
    Check that the three required runtime files exist relative to RUNTIME_ROOT.

    RUNTIME_ROOT is resolved via Path(__file__).resolve().parents[3], which
    walks three levels up from this file (grok/ -> host_shims/ -> runtime/ ->
    project root), placing RUNTIME_ROOT at the innerlight_v_next project root.

    Required paths checked:
      - runtime/entry/runtime_entrypoint_wired.py
      - runtime/router/host_router.py
      - canonical/commands/command_registry.md
    """
    required = (
        RUNTIME_ROOT / "runtime" / "entry" / "runtime_entrypoint_wired.py",
        RUNTIME_ROOT / "runtime" / "router" / "host_router.py",
        RUNTIME_ROOT / "canonical" / "commands" / "command_registry.md",
    )
    return all(path.exists() for path in required)


def _is_command_turn(user_text: str) -> bool:
    """
    A turn is command-shaped only when the first non-whitespace token begins with /.

    run /command and other wrapper-style prose are NOT command activators.
    This matches the shared runtime boundary rule enforced by host_router.py
    and verified by the /verify suite in runtime_entrypoint_wired.py.
    """
    stripped = (user_text or "").lstrip()
    return bool(stripped) and stripped.startswith("/")


def process_user_turn(
    user_text: str,
    normal_conversation_handler: Callable[[str], str],
    *,
    suppress_startup_ack: bool = False,
) -> str:
    """
    Host-owned user-turn boundary.

    - leading slash => command mode
    - all other input => normal conversation

    All output is finalized through response_guard before returning.
    """

    if _runtime_files_present() and _is_command_turn(user_text):
        raw_output = handle_user_turn(user_text)
        return finalize_assistant_output(
            raw_output,
            suppress_startup_ack=suppress_startup_ack,
        )

    raw_output = normal_conversation_handler(user_text)
    return finalize_assistant_output(
        raw_output,
        suppress_startup_ack=suppress_startup_ack,
    )
