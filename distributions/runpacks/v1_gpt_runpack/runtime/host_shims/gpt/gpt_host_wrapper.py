from __future__ import annotations

"""
Thin GPT host ingress wrapper for InnerLight.

Purpose:
- enforce the command boundary before normal GPT conversation flow
- route slash-first input through runtime_entrypoint_wired.handle_user_turn(...)
- return command payloads directly with no conversational bleed
- complete GPT-local runtime append and native artifact handoff
"""


import re
import sys
from pathlib import Path
from typing import Callable

from ...entry.runtime_entrypoint_wired import handle_user_turn, router
from .gpt_runtime_append import append_runtime_snapshot
from .gpt_artifact_handoff import finalize_client_handoff


def _contains_runtime_command(user_input: str) -> bool:
    for line in user_input.splitlines():
        if line.lstrip().startswith("/runtime"):
            return True
    return user_input.lstrip().startswith("/runtime")


def _contains_client_command(user_input: str) -> bool:
    for line in user_input.splitlines():
        if line.lstrip().startswith("/client"):
            return True
    return user_input.lstrip().startswith("/client")


def _extract_delivery_bundle_path(output: str) -> Path | None:
    match = re.search(r"^delivery_bundle:\s*(.+)$", output or "", flags=re.MULTILINE)
    if not match:
        return None
    try:
        path = Path(match.group(1).strip()).expanduser().resolve()
        return path if path.exists() and path.is_file() else None
    except Exception:
        return None


def _extract_delivery_mode_from_router() -> str:
    probe = dict(getattr(router, "host_environment", {}) or {})
    return str(probe.get("delivery_mode") or "none").strip().lower()


def _mark_successful_handoff(delivery_mode: str) -> None:
    """
    Mirror proven GPT-host handoff back into the runtime health surface.

    This is additive host reporting only.
    It does not alter shared builder truth.
    """
    try:
        probe = router.runtime_health_state.setdefault("host_probe_results", {})
        probe["downloadable_artifact_handoff"] = delivery_mode in {
            "host_attachment",
            "download_link",
        }
        probe["delivery_mode"] = delivery_mode
        probe["delivery_access_confirmed"] = True
        probe["supports_user_visible_paths"] = delivery_mode in {
            "visible_path",
            "host_attachment",
            "download_link",
        }
    except Exception:
        pass


def _hybrid_artifact_handoff(bundle_path: Path) -> bool:
    """
    GPT-host hybrid delivery rule.

    Truth rules:
    - bundle existence alone is never success
    - visible_path succeeds only when the path is already host-visible
    - host_attachment / download_link succeed only when the host callback
      actually completes user-visible handoff
    """
    try:
        if not bundle_path.exists() or not bundle_path.is_file():
            return False

        delivery_mode = _extract_delivery_mode_from_router()

        # Chat-only environments: do not simulate delivery.
        from .gpt_artifact_handoff import _is_file_capable_environment
        if not _is_file_capable_environment(delivery_mode):
            return False

        if delivery_mode == "visible_path":
            _mark_successful_handoff(delivery_mode)
            return True

        return False
    except Exception:
        return False


def process_user_turn(
    user_input: str,
    *,
    artifact_handoff_handler: Callable[[Path], bool] | None = None,
) -> str:
    # Host-layer ingress enforcement.
    # Leading slash input must enter through the wired entrypoint boundary
    # (runtime_entrypoint_wired.handle_user_turn) before any normal conversation
    # handling. Non-command input is routed through the conversation path only
    # and is never answered through conversational simulation of commands.
    if not user_input.lstrip().startswith("/"):
        result = router.route(user_input)
        return result.response_text or ""

    # Slash-command path: enforce wired entrypoint boundary first.
    # Shared runtime stays strict and host-neutral.
    # Do not let the shared entrypoint finalize GPT-native handoff.
    output = handle_user_turn(
        user_input,
        artifact_handoff_handler=None,
    )

    if _contains_runtime_command(user_input) and "command: /runtime" in output:
        output = append_runtime_snapshot(output, router)

    if _contains_client_command(user_input):
        delivery_mode = _extract_delivery_mode_from_router()

        if artifact_handoff_handler is not None:

            def wrapped_handler(bundle_path: Path) -> bool:
                handed_off = False
                try:
                    handed_off = bool(artifact_handoff_handler(bundle_path))
                except Exception:
                    handed_off = False

                if handed_off:
                    _mark_successful_handoff(delivery_mode)

                return handed_off

            handler = wrapped_handler
        else:
            handler = _hybrid_artifact_handoff

        output = finalize_client_handoff(
            output,
            artifact_handoff_handler=handler,
            delivery_mode=delivery_mode,
        )

    return output
