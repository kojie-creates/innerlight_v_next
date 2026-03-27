# gpt_runtime_append.py

"""
GPT-local runtime append layer for InnerLight.

Purpose:
- append GPT-local kernel snapshot data to existing /runtime output
- append GPT execution proof to distinguish live execution from simulation
- preserve the current runtime contract
- let the new support layer prove itself before promotion
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ...entry.execution_proof import run_execution_proof
from .gpt_runtime_snapshot import build_runtime_snapshot

# STATE_ROOT derived from __file__ location.
# gpt_runtime_append.py lives at: runtime/host_shims/gpt/
# parents[3] from this file resolves to the runpack root,
# consistent with how runtime_entrypoint_wired.py computes RUNTIME_ROOT.
_STATE_ROOT = Path(__file__).resolve().parents[3] / "runtime_state"


def append_runtime_snapshot(
    base_runtime_output: str,
    router: Any,
) -> str:
    """
    Append GPT-local snapshot data and execution proof to an existing /runtime payload.

    This is intentionally additive:
    - does not replace current runtime output
    - does not mutate router state
    - does not change command routing
    """
    snapshot = build_runtime_snapshot(router)
    kernel_state = snapshot.get("kernel_state", {}) or {}

    appended = [
        base_runtime_output.rstrip(),
        "",
        "GPT LOCAL SNAPSHOT",
        "- model_host: gpt",
        "- adapter: generic+gpt",
        "",
        "GPT KERNEL STATE",
        f"- mode: {kernel_state.get('mode', 'none') or 'none'}",
        f"- command: {kernel_state.get('command', 'none') or 'none'}",
        f"- validation_status: {kernel_state.get('validation_status', 'none') or 'none'}",
        f"- execution_status: {kernel_state.get('execution_status', 'none') or 'none'}",
        f"- blocked_stage: {kernel_state.get('blocked_stage', 'none') or 'none'}",
        f"- packaging_readiness: {kernel_state.get('packaging_readiness', 'none') or 'none'}",
        f"- execution_readiness: {kernel_state.get('execution_readiness', 'none') or 'none'}",
        f"- last_stable_event: {kernel_state.get('last_stable_event', 'none') or 'none'}",
    ]

    host_probe_results = kernel_state.get("host_probe_results") or {}
    if isinstance(host_probe_results, dict):
        appended.extend(
            [
                "",
                "GPT HOST PROBE RESULTS",
                *(
                    [f"- {key}: {value}" for key, value in host_probe_results.items()]
                    if host_probe_results
                    else ["- none"]
                ),
            ]
        )

    notes = kernel_state.get("notes") or []
    if isinstance(notes, list):
        appended.extend(
            [
                "",
                "GPT SNAPSHOT NOTES",
                *([f"- {item}" for item in notes] if notes else ["- none"]),
            ]
        )

    # Execution proof block — appended last.
    # Invokes run_execution_proof() via the shared execution_proof module.
    # A confirmed state with a valid nonce and timestamp is only producible
    # by real Python execution (file write + hash + readback cycle).
    # Fails gracefully: any exception yields proof_state: unavailable
    # and leaves all preceding output intact.
    try:
        proof = run_execution_proof(_STATE_ROOT)
        # Extract timestamp from proof filename: proof_{nonce}_{timestamp}.txt
        ts = "none"
        if proof.proof_path:
            try:
                stem = Path(proof.proof_path).stem  # proof_{nonce}_{timestamp}
                parts = stem.split("_", 2)
                ts = parts[2] if len(parts) == 3 else "none"
            except Exception:
                ts = "none"
        appended.extend(
            [
                "",
                "GPT EXECUTION PROOF",
                f"- execution_state: {proof.state}",
                f"- nonce: {proof.nonce[:8]}",
                f"- timestamp: {ts}",
                f"- sha256: {proof.sha256[:16] if proof.sha256 else 'none'}",
            ]
        )
    except Exception as exc:
        appended.extend(
            [
                "",
                "GPT EXECUTION PROOF",
                "- execution_state: unavailable",
                f"- reason: {' '.join(str(exc).split()[:10])}",
            ]
        )

    return "\n".join(appended).rstrip() + "\n"
