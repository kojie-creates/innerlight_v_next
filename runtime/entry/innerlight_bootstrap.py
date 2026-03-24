#!/usr/bin/env python3
"""
InnerLight drag-and-drop bootstrap launcher.

Purpose:
- give a new project one obvious entry point
- ensure slash commands hit the wired runtime boundary first
- keep normal conversation input on the normal path

Usage:
1. Put this file in the same folder as:
   - runtime_entrypoint_wired.py
   - gpt_host_wrapper.py or grok_host_wrapper.py (optional but preferred)
2. Set INNERLIGHT_HOST environment variable to select the host shim:
   - "gpt"  => runtime.host_shims.gpt.gpt_host_wrapper
   - "grok" => runtime.host_shims.grok.grok_host_wrapper
   - unset  => falls back to wired entrypoint directly
3. Run:
   python innerlight_bootstrap.py "/help"

Examples:
   INNERLIGHT_HOST=gpt  python innerlight_bootstrap.py "/runtime"
   INNERLIGHT_HOST=grok python innerlight_bootstrap.py "/runtime"
   python innerlight_bootstrap.py "/client chelsea-schoonover"
   python innerlight_bootstrap.py "hello there"
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from distributions.runpacks.innerlight_v_next_gpt_runpack.runtime import router


def _set_runtime_host_identity(model_host: str, model_variant: str = "none") -> None:
    runtime_state = getattr(router, "runtime_health_state", None)

    if runtime_state is None:
        return

    runtime_state["runtime_model_host"] = str(model_host or "host_unspecified").strip()
    runtime_state["runtime_model_variant"] = str(model_variant or "none").strip()


def _load_runtime_handler(host: str | None = None):
    """
    Host flag (Option A): select the correct shim via the host argument
    or the INNERLIGHT_HOST environment variable.

    Supported values: "gpt", "grok"
    Fallback: wired runtime entrypoint directly
    """
    resolved_host = (host or os.environ.get("INNERLIGHT_HOST", "")).strip().lower()

    if resolved_host == "grok":
        try:
            from runtime.host_shims.grok.grok_host_wrapper import process_user_turn

            _set_runtime_host_identity(
                model_host="grok",
                model_variant="none",
            )
            return process_user_turn, "grok_host_wrapper.process_user_turn"
        except Exception as exc:
            raise RuntimeError(
                "INNERLIGHT_HOST=grok but grok_host_wrapper could not be loaded."
            ) from exc

    if resolved_host == "gpt" or not resolved_host:
        try:
            from runtime.host_shims.gpt.gpt_host_wrapper import process_user_turn

            _set_runtime_host_identity(
                model_host="gpt",
                model_variant="none",
            )
            return process_user_turn, "gpt_host_wrapper.process_user_turn"
        except Exception:
            pass

    try:
        from runtime.entry.runtime_entrypoint_wired import handle_user_turn

        _set_runtime_host_identity(
            model_host=resolved_host or "host_unspecified",
            model_variant="none",
        )
        return handle_user_turn, "runtime_entrypoint_wired.handle_user_turn"
    except Exception as exc:
        raise RuntimeError(
            "Could not load InnerLight runtime boundary. "
            "Make sure this file lives beside runtime_entrypoint_wired.py "
            "or a supported host wrapper."
        ) from exc


def run_innerlight(user_input: str, host: str | None = None) -> str:
    handler, _source = _load_runtime_handler(host=host)
    result = handler(user_input)
    return result if isinstance(result, str) else str(result)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run InnerLight through the real command boundary."
    )
    parser.add_argument(
        "user_input",
        nargs="*",
        help="The exact user input to send into InnerLight, including slash commands.",
    )
    parser.add_argument(
        "--host",
        default=None,
        help='Host shim to use: "gpt" or "grok". Overrides INNERLIGHT_HOST env var.',
    )
    args = parser.parse_args()

    raw_input = " ".join(args.user_input).strip()
    if not raw_input:
        print(
            'Usage: python innerlight_bootstrap.py "/help"\n'
            'Example: INNERLIGHT_HOST=grok python innerlight_bootstrap.py "/runtime"\n'
            'Example: python innerlight_bootstrap.py --host grok "/runtime"'
        )
        return 1

    try:
        output = run_innerlight(raw_input, host=args.host)
        print(output.rstrip())
        return 0
    except Exception as exc:
        print(
            "command: system\n"
            "status: blocked\n"
            "reason: bootstrap_error\n"
            f"detail: {exc}"
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
