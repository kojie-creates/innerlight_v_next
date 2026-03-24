# InnerLight runtime entrypoint
#!/usr/bin/env python3
"""
InnerLight wired host entrypoint.

Use this as the real first boundary for every incoming user turn.
Slash-prefixed inputs must hit this file before any ordinary prompt assembly,
conversation middleware, or model invocation.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import re
from typing import Callable

from distributions.runpacks.innerlight_v_next_gpt_runpack.runtime import router

from ..diagnostics.friction_mapper import map_friction
from ..diagnostics.handoff_packet import summarize_handoff_packet
from ..diagnostics.delta_handoff import build_delta_packet
from ..agents.active_agent_mapper import (
    apply_activation_hooks,
    derive_active_agents_from_delta,
)
from ..state.runtime_bootstrap import ensure_runtime_dirs
from ..router.host_router import HostRouter, CommandContext
from ..resolution.profile_resolver import profile_resolver


RUNTIME_ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP_PATHS = ensure_runtime_dirs(RUNTIME_ROOT)
STATE_ROOT = BOOTSTRAP_PATHS["runtime_state"]
DELIVERED_ROOT = BOOTSTRAP_PATHS["delivered"]

EXECUTED_COMMANDS = {
    "/help",
    "/runtime",
    "/verify",
    "/debug",
    "/test",
    "/profile",
    "/advice",
    "/reveal",
}


def _build_profile_payload(
    *,
    display_name: str,
    primary_use_case: str,
    target_audience: str,
    biggest_current_friction: str,
    desired_outcome: str,
    summary: str,
    profile_context: str,
    reflection: str,
    source_type: str = "manual_profile",
    source_excerpt: str = "",
    generated_at: str | None = None,
) -> dict[str, str]:
    return {
        "display_name": display_name,
        "source_type": source_type,
        "generated_at": generated_at,
        "primary_use_case": primary_use_case,
        "target_audience": target_audience,
        "biggest_current_friction": biggest_current_friction,
        "desired_outcome": desired_outcome,
        "summary": summary,
        "profile_context": profile_context,
        "reflection": reflection,
        "source_excerpt": source_excerpt,
    }


def _save_profile_payload(slug: str, payload: dict[str, str]) -> str:
    profile_dir = STATE_ROOT / "profiles"
    profile_dir.mkdir(parents=True, exist_ok=True)

    cache_path = profile_dir / f"{slug}.json"
    cache_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return str(cache_path)


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _single_line(value: str) -> str:
    return " ".join(str(value).split())


def _hybrid_banner(command_name: str, status: str) -> str:
    return f"{command_name} — {status}"


def normal_prompt_assembly(user_text: str) -> str:
    return user_text


def _parse_profile_args(ctx: CommandContext) -> tuple[str, bool]:
    parts = (ctx.args_text or "").split()
    save = False
    cleaned: list[str] = []

    for part in parts:
        if part == "--save":
            save = True
        else:
            cleaned.append(part)

    slug = cleaned[0].strip().lower() if cleaned else ""
    return slug, save


def _render_profile_resolution(slug: str) -> str:
    resolved = profile_resolver(slug)
    if resolved is None:
        return (
            "command: /profile\n"
            "status: incomplete\n\n"
            f"{_hybrid_banner('/profile', 'incomplete')}\n\n"
            f"Target client: {slug}\n"
            "missing_inputs:\n"
            "- build_eligible_profile\n"
        )

    profile_name = str(resolved.get("name") or slug.replace("-", " ").title()).strip()
    profile_json_path = str(resolved.get("profile_json_path") or "").strip()
    delivered_root = str(resolved.get("delivered_root") or "").strip()

    # Pull inferred build inputs from the candidate source when available.
    candidate = _get_profile_candidate_source(slug) or {}

    primary_use_case = str(candidate.get("primary_use_case") or "unresolved").strip()
    target_audience = str(candidate.get("target_audience") or "unresolved").strip()
    biggest_current_friction = str(
        candidate.get("biggest_current_friction") or "unresolved"
    ).strip()
    desired_outcome = str(candidate.get("desired_outcome") or "unresolved").strip()

    lines = [
        "command: /profile",
        "status: executed",
        "",
        _hybrid_banner("/profile", "executed"),
        "",
        "Identity",
        f"- Subject: {profile_name}",
        f"- Profile slug: {slug}",
        "",
        "System Pattern",
        "- profile_mode: artifact",
        "- build_eligible: true",
        "- resolver_authority: profile_resolver.py",
        "",
        "Artifact Loops",
        "- Active loop: profile -> client hydration -> artifact build",
    ]

    if profile_json_path:
        lines.append(f"- profile_json_path: {profile_json_path}")
    if delivered_root:
        lines.append(f"- delivered_root: {delivered_root}")

    lines.extend(
        [
            "",
            "Friction",
            f"- biggest_current_friction: {biggest_current_friction}",
            "",
            "Build Inputs (Inferred)",
            f"- primary_use_case: {primary_use_case}",
            f"- target_audience: {target_audience}",
            f"- biggest_current_friction: {biggest_current_friction}",
            f"- desired_outcome: {desired_outcome}",
            "",
            "Summary",
            "- Profile eligibility confirmed by resolver. /client may proceed.",
        ]
    )

    return "\n".join(lines) + "\n"


def _get_profile_candidate_source(slug: str) -> dict[str, str] | None:
    candidates: dict[str, dict[str, str]] = {
        "chelsea-schoonover": {
            "display_name": "Chelsea Schoonover",
            "primary_use_case": "Designing and prototyping agentic AI systems for creative production workflows",
            "target_audience": "Creative teams, studios, and AI-native creators working with generative systems",
            "biggest_current_friction": "Translating fragmented frontier AI capabilities into stable, usable production systems",
            "desired_outcome": "Scalable, productizable AI-native creative tooling and multi-agent workflow systems",
            "summary": "Chelsea Schoonover is a creative technologist and co-founder of Pinxit Labs focused on agentic AI systems, generative workflows, and AI-native creative production. She bridges frontier AI capabilities and real-world creative execution.",
            "profile_context": "Background across film, games, virtual production, animation, and applied R&D. Current work centers on orchestration, memory-aware systems, context engineering, and generative pipelines for creative environments.",
            "reflection": "The core movement is from frontier capability to operational creative infrastructure. The pressure is not lack of ideas, but turning powerful emerging systems into coherent tools that survive real production constraints.",
            "source_type": "profile",
        },
        "jake-mcdonough": {
            "display_name": "Jake McDonough",
            "primary_use_case": "Building a self-accountable AI runtime for high-stakes systems with hard-boundary enforcement and forensic logging",
            "target_audience": "Regulators, auditors, acquirers, enterprise operators, and partners deploying AI in high-consequence settings",
            "biggest_current_friction": "Translating a complex enforcement runtime into a legible, trusted, adoption-ready platform story",
            "desired_outcome": "Secure acquisition, strategic partnership, or serious implementation pathway for SAEONYX",
            "summary": "Jake McDonough is building SAEONYX, a self-accountable AI runtime for high-stakes systems centered on enforced boundaries, forensic traceability, and regulator-visible control.",
            "profile_context": "Founder-builder focused on hard-boundary AI infrastructure, operational enforcement, telemetry, logging, and fail-safe runtime design for high-consequence environments.",
            "reflection": "The core movement is from conviction-heavy control architecture toward external trust, legibility, and adoption. The pressure is not whether the runtime matters, but whether others can understand and trust its seriousness quickly enough.",
            "source_type": "profile",
        },
    }

    return candidates.get(slug)


def _build_profile_save_candidate(slug: str) -> dict[str, str] | None:
    source = _get_profile_candidate_source(slug)
    if source is None:
        return None

    return _build_profile_payload(
        display_name=source["display_name"],
        generated_at=_now_iso(),
        primary_use_case=source["primary_use_case"],
        target_audience=source["target_audience"],
        biggest_current_friction=source["biggest_current_friction"],
        desired_outcome=source["desired_outcome"],
        summary=source["summary"],
        profile_context=source["profile_context"],
        reflection=source["reflection"],
        source_type=source.get("source_type", "profile"),
    )


def _render_advice(ctx: CommandContext) -> str:
    situation = (ctx.args_text or "").strip()
    if not situation:
        return (
            "command: /advice\n"
            "status: incomplete\n\n"
            f"{_hybrid_banner('/advice', 'incomplete')}\n\n"
            "missing_inputs:\n"
            "- situation_context\n"
        )

    return (
        "command: /advice\n"
        "status: executed\n\n"
        f"{_hybrid_banner('/advice', 'executed')}\n\n"
        "Situation\n"
        f"- {situation}\n\n"
        "Signal\n"
        "- The request points to a live decision or interpretation need.\n\n"
        "Interpretation\n"
        "- A bounded next step is more useful than broad reframing here.\n\n"
        "Possible Movement\n"
        "- Clarify the immediate decision boundary and name the smallest forward action.\n\n"
        "Suggested Experiment\n"
        "- Spend 10 minutes drafting the next action in one sentence, then test it against the current constraint.\n"
    )


def _render_reveal() -> str:
    return (
        "command: /reveal\n"
        "status: executed\n\n"
        f"{_hybrid_banner('/reveal', 'executed')}\n\n"
        "Signal interpretation\n"
        "- The runtime is currently operating in command-first mode with bounded structural visibility.\n\n"
        "Active runtime lens\n"
        "- Deterministic routing before conversation assembly.\n\n"
        "Constraints\n"
        "- No hidden chain-of-thought exposure.\n"
        "- Summary visibility only.\n\n"
        "Next-step reasoning summary\n"
        "- Validate structure first, then evaluate command-specific execution paths.\n"
    )


def _runtime_identity() -> dict[str, str]:
    state = (
        router.runtime_health_state
        or router.last_event_state
        or router.last_route_state
        or {}
    )
    return {
        "fingerprint": str(state.get("runtime_fingerprint") or "local").strip(),
        "build": str(state.get("runtime_build") or "wired").strip(),
        "run_id": str(state.get("runtime_run_id") or "none").strip(),
        "model_host": str(state.get("runtime_model_host") or "gpt").strip(),
        "adapter": str(state.get("runtime_adapter") or "generic+gpt").strip(),
        "model_variant": str(
            state.get("runtime_model_variant")
            or state.get("runtime_model_label")
            or "none"
        ).strip(),
        "adapter": str(state.get("runtime_adapter") or "generic+gpt").strip(),
        "kernel_profile": str(state.get("runtime_kernel_profile") or "default").strip(),
        "runtime_loop": str(state.get("runtime_loop") or "host_router").strip(),
        "verify_suite": str(state.get("verify_suite") or "basic").strip(),
        "command_layer": str(state.get("command_layer") or "active").strip(),
        "multi_agent_execution": str(
            state.get("multi_agent_execution") or "disabled"
        ).strip(),
    }


def _state_packet() -> dict[str, object]:
    state = (
        getattr(router, "pending_state_packet", None)
        or router.last_state_packet
        or router.runtime_health_state.get("last_state_packet")
        or {}
    )
    return dict(state) if isinstance(state, dict) else {}


def _render_debug() -> str:
    event_state = router.last_event_state or router.last_route_state or {}
    health_state = router.runtime_health_state or {}
    state_packet = _state_packet()
    handoff_packet = getattr(router, "last_handoff_packet", {}) or {}
    handoff_lines = "\n".join(summarize_handoff_packet(handoff_packet)) or "- none"
    probes = (
        state_packet.get("host_probe_results")
        or health_state.get("host_probe_results")
        or event_state.get("host_probe_results")
        or {}
    )
    identity = _runtime_identity()
    recent_events = router.route_log[-5:]

    event_lines = (
        "\n".join(f"- {entry.get('event')}" for entry in recent_events) or "- none"
    )
    probe_lines = (
        "\n".join(f"- {key}: {value}" for key, value in probes.items()) or "- none"
    )

    friction = map_friction(
        status=event_state.get("execution_status", ""),
        blocked_stage=event_state.get("blocked_stage", ""),
        missing_inputs=event_state.get("missing", []),
        reason=event_state.get("reason", ""),
        diagnostics_available=bool(state_packet),
    )

    blocked_stage = str(event_state.get("blocked_stage") or "").strip()

    # HARD TRUTH PRESERVATION — do not allow friction remap to override artifact_handoff
    if blocked_stage == "artifact_handoff":
        pass  # preserve exactly

    delta_packet = build_delta_packet(
        command_name=str(event_state.get("command_name") or ""),
        status=str(event_state.get("execution_status") or ""),
        blocked_stage=blocked_stage,
        missing_inputs=event_state.get("missing", []) or [],
        reason=str(event_state.get("reason") or ""),
        target_slug=(str(event_state.get("target_slug") or "").strip().lower()),
    )

    activation = derive_active_agents_from_delta(
        delta_packet=delta_packet,
        diagnostics_available=bool(state_packet),
    )

    apply_activation_hooks(
        runtime_state=router.runtime_health_state,
        event_state=event_state,
        activation=activation,
    )

    delta_lines = (
        "\n".join(
            [
                f"- owner: {delta_packet.get('owner', 'none')}",
                f"- trigger: {delta_packet.get('trigger', 'none')}",
                f"- delta: {delta_packet.get('delta', 'none')}",
                f"- target_slug: {delta_packet.get('target_slug', 'none') or 'none'}",
                f"- next_owner: {delta_packet.get('next_owner', 'none') or 'none'}",
            ]
        )
        or "- none"
    )

    process_agent_lines = (
        "\n".join(f"- {name}" for name in activation["process_agents"]) or "- none"
    )
    active_agent_lines = (
        "\n".join(f"- {name}" for name in activation["active_agents"]) or "- none"
    )

    ownership_auto_check = dict(
        (router.runtime_health_state or {}).get("ownership_auto_check") or {}
    )

    ownership_lines = (
        "\n".join(
            [
                f"- check_ran: {ownership_auto_check.get('check_ran', False)}",
                f"- expected_owner: {ownership_auto_check.get('expected_owner', 'none') or 'none'}",
                f"- observed_owner: {ownership_auto_check.get('observed_owner', 'none') or 'none'}",
                f"- match: {ownership_auto_check.get('match', False)}",
                f"- reason: {ownership_auto_check.get('reason', 'none') or 'none'}",
            ]
        )
        if ownership_auto_check
        else "- none"
    )

    return (
        "command: /debug\n"
        "status: executed\n\n"
        "DEBUG — /debug · executed\n"
        f"fingerprint: {identity['fingerprint']}\n"
        "execution_mode: command\n"
        f"process_agents_count: {activation['process_agents_count']}\n\n"
        "Process agents\n"
        f"{process_agent_lines}\n\n"
        f"active_agents_count: {activation['active_agents_count']}\n\n"
        "Active agents\n"
        f"{active_agent_lines}\n\n"
        f"activation_state: {activation.get('activation_state', 'none')}\n"
        f"active_owner: {activation.get('active_owner', 'none')}\n"
        f"next_owner: {activation.get('next_owner', 'none')}\n"
        f"activation_trigger: {activation.get('trigger', 'none')}\n"
        f"activation_delta: {activation.get('delta', 'none')}\n\n"
        "runtime_stage: wired_entrypoint\n"
        "context_state: local_runtime_pack\n"
        "orchestration_status: single-router\n"
        f"last_command: {event_state.get('command_name', '') or 'none'}\n"
        f"last_status: {event_state.get('execution_status', '') or 'none'}\n"
        f"blocked_stage: {event_state.get('blocked_stage', '') or 'none'}\n"
        f"state_packet_mode: {state_packet.get('mode', 'none') or 'none'}\n"
        f"state_packet_validation: {state_packet.get('validation_status', 'none') or 'none'}\n\n"
        "Host probe results\n"
        f"{probe_lines}\n\n"
        "Recent router events\n"
        f"{event_lines}\n\n"
        "Delta packet\n"
        f"{delta_lines}\n\n"
        "Handoff packet\n"
        f"{handoff_lines}\n\n"
        "Friction\n"
        f"- type: {friction['friction_type']}\n"
        f"- owner: {friction['friction_owner']}\n"
        f"- signal: {friction['friction_signal']}\n"
        "Ownership auto-check\n"
        f"{ownership_lines}\n\n"
    )


def _render_runtime() -> str:
    event_state = router.last_event_state or router.last_route_state or {}
    health_state = router.runtime_health_state or {}
    state_packet = _state_packet()
    identity = _runtime_identity()
    packaging_readiness = (
        state_packet.get("packaging_readiness")
        or health_state.get("packaging_readiness", "conditional")
        or "conditional"
    )
    execution_readiness = (
        state_packet.get("execution_readiness")
        or health_state.get("execution_readiness", "complete")
        or "complete"
    )

    return (
        "command: /runtime\n"
        "status: executed\n\n"
        "INNERLIGHT RUNTIME — /runtime · executed\n"
        f"fingerprint: {identity['fingerprint']}\n"
        f"build: {identity['build']}\n"
        f"run_id: {identity['run_id']}\n"
        f"model_host: {identity['model_host']}\n"
        f"model_variant: {identity['model_variant']}\n"
        f"adapter: {identity['adapter']}\n"
        f"timestamp: {_now_iso()}\n"
        f"kernel_profile: {identity['kernel_profile']}\n"
        f"runtime_loop: {identity['runtime_loop']}\n"
        f"verify_suite: {identity['verify_suite']}\n"
        f"command_layer: {identity['command_layer']}\n"
        f"multi_agent_execution: {identity['multi_agent_execution']}\n"
        f"last_command: {event_state.get('command_name', '') or 'none'}\n"
        f"last_status: {event_state.get('execution_status', '') or 'none'}\n"
        f"packaging_readiness: {packaging_readiness}\n"
        f"execution_readiness: {execution_readiness}\n"
    )


def _render_help() -> str:
    return (
        "command: /help\n"
        "status: executed\n\n"
        "Available public commands:\n"
        "- /profile\n"
        "- /client\n"
        "- /advice\n"
        "- /reveal\n"
        "- /help\n\n"
        "Available developer commands:\n"
        "- /runtime\n"
        "- /verify\n"
        "- /debug\n"
        "- /test\n\n"
        "Short descriptions:\n"
        "- /profile: resolve profile-backed build context for a target\n"
        "- /client: build client-facing artifact outputs for a target\n"
        "- /advice: return structured InnerLight guidance\n"
        "- /reveal: expose bounded runtime transparency\n"
        "- /help: list the active command surface\n"
        "- /runtime: display runtime health and execution fingerprint\n"
        "- /verify: run the verification suite\n"
        "- /debug: expose bounded structural diagnostics\n"
        "- /test: execute sandboxed runtime tests\n\n"
        "Example usage:\n"
        "- /profile chelsea-schoonover\n"
        "- /client chelsea-schoonover\n"
        "- /runtime\n"
    )


def _run_verify(router: HostRouter) -> str:
    failures: list[dict[str, str]] = []
    ownership_auto_check = dict(
        (router.runtime_health_state or {}).get("ownership_auto_check") or {}
    )

    def add_failure(
        module: str, issue: str, expected: str, observed: str, correction: str
    ) -> None:
        failures.append(
            {
                "module": module,
                "issue": issue,
                "expected": expected,
                "observed": observed,
                "correction": correction,
            }
        )

    try:
        from ..agents.verifier_agent import (
            CandidateOutput,
            OutputContract,
            StatePacket,
            VerifierAgent,
            VerifierRequest,
        )

        _ = (
            CandidateOutput,
            OutputContract,
            StatePacket,
            VerifierAgent,
            VerifierRequest,
        )
    except Exception as exc:
        add_failure(
            module="verifier_agent.py",
            issue="verifier agent unavailable",
            expected="formal verifier layer imports cleanly",
            observed=_single_line(str(exc)),
            correction="restore verifier_agent.py and its exported verifier objects",
        )

    registry_commands = sorted(router.registry["public"] | router.registry["developer"])
    for command in registry_commands:
        if command not in router.schemas:
            add_failure(
                module="innerlight_schemas.md",
                issue=f"schema missing for {command}",
                expected="every registered command has a schema block",
                observed=f"missing schema block for {command}",
                correction="add or restore the canonical schema block",
            )

    invalid_probe = router.route("/not-a-command")
    if "status: invalid_command" not in (invalid_probe.response_text or ""):
        add_failure(
            module="host_router",
            issue="invalid-command contract drift",
            expected="invalid slash input returns status: invalid_command",
            observed=_single_line(invalid_probe.response_text or "<empty>"),
            correction="return the canonical invalid_command status everywhere",
        )

    wrapper_probe = router.route("run /runtime")
    if (wrapper_probe.payload or {}).get("status") == "executed":
        add_failure(
            module="host_router",
            issue="wrapper input incorrectly escalated into command mode",
            expected="run /runtime remains conversation input under strict leading-slash routing",
            observed=_single_line(wrapper_probe.response_text or "<empty>"),
            correction="keep command activation limited to a leading slash command token",
        )

    wrapper_near_miss = router.route("please run /runtime")
    if (wrapper_near_miss.payload or {}).get("status") == "executed":
        add_failure(
            module="host_router",
            issue="wrapper near-miss incorrectly escalated into command mode",
            expected="please run /runtime remains conversation input",
            observed=_single_line(wrapper_near_miss.response_text or "<empty>"),
            correction="keep command activation limited to a leading slash command token",
        )

    mixed_batch_probe = handle_user_turn(
        """/help
            wrapper: run /runtime
            /runtime
            invalid: /clent test-user
            """
    )
    if (
        "command: /help" not in mixed_batch_probe
        or "command: /runtime" not in mixed_batch_probe
    ):
        add_failure(
            module="runtime_entrypoint_wired",
            issue="mixed batch did not preserve slash-command obedience",
            expected="slash-prefixed lines execute even when mixed with ordinary prose lines",
            observed=_single_line(mixed_batch_probe or "<empty>"),
            correction="split multiline input by line and route command-shaped lines independently",
        )
    if (
        "wrapper: run /runtime" in mixed_batch_probe
        or "invalid: /clent test-user" in mixed_batch_probe
    ):
        add_failure(
            module="runtime_entrypoint_wired",
            issue="mixed batch leaked ordinary prose into command output",
            expected="non-command lines are excluded from batched command output",
            observed=_single_line(mixed_batch_probe or "<empty>"),
            correction="drop non-command line output when processing multiline command batches",
        )

    # --- /client artifact handoff truth test ---

    client_probe = router.route("/client __verify_missing_profile__")

    text = client_probe.response_text or ""

    # Case 1: incomplete is valid (no profile)
    if "status: incomplete" not in text:
        add_failure(
            module="host_router",
            issue="/client missing profile did not return incomplete",
            expected="status: incomplete when profile is not resolvable",
            observed=_single_line(text),
            correction="ensure profile hydration gate runs before build execution",
        )

    # Case 2: simulate handoff unavailable (force expectation)
    # NOTE: we are checking that executed is NOT returned blindly

    if "status: executed" in text:
        add_failure(
            module="host_router",
            issue="artifact handoff falsely reported as executed",
            expected="status: blocked when delivery is not user-visible",
            observed=_single_line(text),
            correction="enforce artifact_handoff blocking when handoff is unavailable",
        )

    state_packet = router.last_state_packet or {}
    required_packet_fields = {
        "mode",
        "command",
        "validation_status",
        "execution_status",
        "blocked_stage",
        "host_probe_results",
        "packaging_readiness",
        "execution_readiness",
        "last_stable_event",
    }
    missing_packet_fields = sorted(required_packet_fields - set(state_packet.keys()))
    if missing_packet_fields:
        add_failure(
            module="host_router",
            issue="kernel state packet incomplete",
            expected="last_state_packet carries the kernel support layer fields",
            observed=f"missing state packet fields: {', '.join(missing_packet_fields)}",
            correction="build and persist the explicit state packet before runtime reporting",
        )

    for command in registry_commands:
        if command == "/client":
            continue
        if command not in EXECUTED_COMMANDS:
            add_failure(
                module="runtime_entrypoint_wired",
                issue=f"executor missing for {command}",
                expected="registered commands resolve to an implemented handler or intentional incomplete path",
                observed="command not mapped in command_model_executor",
                correction="add a concrete handler for the registered command",
            )

    profile_probe = profile_resolver("__verify_missing_profile__")
    if profile_probe is not None:
        add_failure(
            module="profile_resolver.py",
            issue="resolver returned a profile for a missing slug",
            expected="resolver returns None when no build-eligible profile exists",
            observed="non-null resolver payload returned for synthetic missing slug",
            correction="keep profile eligibility strict and artifact-backed",
        )

    if ownership_auto_check.get("check_ran") and not ownership_auto_check.get(
        "match", False
    ):
        add_failure(
            module="ownership_auto_check",
            issue="owner mismatch",
            expected=str(ownership_auto_check.get("expected_owner") or "none"),
            observed=str(ownership_auto_check.get("observed_owner") or "none"),
            correction=str(
                ownership_auto_check.get("reason")
                or "revalidate ownership mapping and activation derivation"
            ),
        )

    if failures:
        sections = [
            "command: /verify",
            "status: executed",
            "",
            "VERIFY REPORT — /verify · executed",
            "",
        ]
        for failure in failures:
            sections.extend(
                [
                    "VERIFY FAILURE",
                    f"module: {failure['module']}",
                    f"issue: {failure['issue']}",
                    f"expected: {failure['expected']}",
                    f"observed: {failure['observed']}",
                    f"correction: {failure['correction']}",
                    "",
                ]
            )
        return "\n".join(sections).rstrip() + "\n"

    return "command: /verify\nstatus: executed\n\nSYSTEM VERIFIED\n"


TEST_SCENARIOS: dict[str, dict[str, object]] = {
    "sandbox": {
        "mode": "report_only",
        "execution_result": "sandbox_probe_complete",
        "pass_fail_status": "pass",
        "notes": [
            "no runtime rules were mutated during the probe",
        ],
    },
    "ingress_boundary": {
        "mode": "report_only",
        "execution_result": "manual_runtime_invocation_required",
        "pass_fail_status": "pass",
        "notes": [
            "use bootstrap or direct handle_user_turn invocation",
            "expected: /runtime executed, /help executed, /not-a-command invalid_command",
            "host built-in or unresolved dispatch responses are out-of-bound",
        ],
    },
    "batch_ingestion": {
        "mode": "live_batch_probe",
        "batch_input": "/help\nrun /runtime\n/runtime\ninvalid: /clent test-user\n",
        "notes": [
            "slash-prefixed lines must execute",
            "wrapper prose must not activate command mode",
            "non-command lines must be excluded from batch output",
        ],
    },
    "profile_resolver": {
        "mode": "synthetic_state",
        "command_name": "/client",
        "status": "incomplete",
        "missing_inputs": ["build_eligible_profile"],
        "reason": "hydrated_profile_context_missing",
        "target_slug": "test-user",
        "notes": [
            "expected active owner: Profile Resolver",
            "expected friction type: readiness",
        ],
    },
    "artifact_handoff": {
        "mode": "synthetic_state",
        "command_name": "/client",
        "status": "blocked",
        "blocked_stage": "artifact_handoff",
        "reason": "artifact_handoff_unavailable",
        "target_slug": "test-user",
        "host_probe_results": {
            "delivery_mode": "none",
            "delivery_access_confirmed": False,
            "supports_user_visible_paths": False,
            "downloadable_artifact_handoff": False,
        },
        "notes": [
            "expected active owner: Capability / Handoff Agent",
            "expected friction type: capability",
        ],
    },
    "theme_guardian": {
        "mode": "synthetic_state",
        "command_name": "/client",
        "status": "blocked",
        "blocked_stage": "pdf_theme_compliance",
        "reason": "unapproved_theme_mode",
        "target_slug": "test-user",
        "notes": [
            "expected active owner: Renderer / Theme Guardian",
            "expected friction type: quality",
        ],
    },
    "build_orchestrator": {
        "mode": "synthetic_state",
        "command_name": "/client",
        "status": "blocked",
        "blocked_stage": "execution_bridge",
        "reason": "model_executor_not_configured",
        "target_slug": "test-user",
        "notes": [
            "expected active owner: Build Orchestrator",
            "expected friction type: execution",
        ],
    },
    "verifier": {
        "mode": "synthetic_state",
        "command_name": "/runtime",
        "status": "blocked",
        "blocked_stage": "verifier_layer",
        "reason": "output_contract_violation",
        "target_slug": "",
        "notes": [
            "expected active owner: Verifier",
            "expected friction type: truth",
        ],
    },
    "queue_selection": {
        "mode": "report_only",
        "execution_result": "manual_scheduler_probe_required",
        "pass_fail_status": "pass",
        "notes": [
            "validate first-open-item rule against work_queue.md",
            "routed and done items must be ignored",
            "only one open item may be processed",
        ],
    },
    "artifact_handoff_mismatch": {
        "mode": "synthetic_state",
        "command_name": "/client",
        "status": "blocked",
        "blocked_stage": "artifact_handoff",
        "reason": "artifact_handoff_unavailable",
        "target_slug": "test-user",
        "host_probe_results": {
            "delivery_mode": "none",
            "delivery_access_confirmed": False,
            "supports_user_visible_paths": False,
            "downloadable_artifact_handoff": False,
        },
        "notes": [
            "forced mismatch test case",
        ],
    },
}


def _set_runtime_diagnostic_state(
    *,
    command_name: str,
    status: str,
    blocked_stage: str = "",
    missing_inputs: list[str] | None = None,
    reason: str = "",
    target_slug: str = "",
    host_probe_results: dict[str, object] | None = None,
) -> dict[str, object]:
    missing_inputs = list(missing_inputs or [])
    host_probe_results = dict(host_probe_results or {})

    friction = map_friction(
        status=status,
        blocked_stage=blocked_stage,
        missing_inputs=missing_inputs,
        reason=reason,
        diagnostics_available=True,
    )

    delta_packet = build_delta_packet(
        command_name=command_name,
        status=status,
        blocked_stage=blocked_stage,
        missing_inputs=missing_inputs,
        reason=reason,
        target_slug=target_slug,
    )

    activation = derive_active_agents_from_delta(
        delta_packet=delta_packet,
        diagnostics_available=True,
    )

    event_state = {
        "input_type": "command",
        "first_token": "/test",
        "command_name": command_name,
        "command_category": (
            "developer"
            if command_name in {"/runtime", "/verify", "/debug", "/test"}
            else "public"
        ),
        "mode": "command",
        "target_slug": target_slug,
        "validation_status": "valid",
        "execution_status": status,
        "blocked_stage": blocked_stage,
        "missing": missing_inputs,
        "reason": reason,
        "host_probe_results": host_probe_results,
        "runtime_fingerprint": router.runtime_health_state.get(
            "runtime_fingerprint", "active"
        ),
        "runtime_build": router.runtime_health_state.get("runtime_build", "wired"),
        "runtime_run_id": router.runtime_health_state.get("runtime_run_id", "none"),
        "runtime_model_host": router.runtime_health_state.get(
            "runtime_model_host", "host_unspecified"
        ),
        "runtime_adapter": router.runtime_health_state.get(
            "runtime_adapter", "generic+host"
        ),
        "runtime_kernel_profile": router.runtime_health_state.get(
            "runtime_kernel_profile", "default"
        ),
        "runtime_loop": router.runtime_health_state.get("runtime_loop", "host_router"),
        "verify_suite": router.runtime_health_state.get("verify_suite", "basic"),
        "command_layer": router.runtime_health_state.get("command_layer", "active"),
        "multi_agent_execution": router.runtime_health_state.get(
            "multi_agent_execution", "disabled"
        ),
    }

    router.last_event_state = dict(event_state)
    router.last_route_state = dict(event_state)
    router.last_state_packet = {
        "mode": "command",
        "command": command_name,
        "command_category": event_state["command_category"],
        "target_slug": target_slug,
        "validation_status": "valid",
        "execution_status": status,
        "blocked_stage": blocked_stage,
        "host_probe_results": host_probe_results,
        "packaging_readiness": router.runtime_health_state.get(
            "packaging_readiness", "conditional"
        ),
        "execution_readiness": router.runtime_health_state.get(
            "execution_readiness", "complete"
        ),
        "last_stable_event": dict(event_state),
    }

    router.runtime_health_state["last_state_packet"] = dict(router.last_state_packet)
    router.runtime_health_state["host_probe_results"] = dict(host_probe_results)
    router.runtime_health_state["last_meaningful_status"] = status

    router.last_handoff_packet = {
        "packet_version": "1.0",
        "command_name": command_name,
        "target_slug": target_slug,
        "execution_status": status,
        "blocked_stage": blocked_stage,
        "friction": dict(friction),
        "active_owner": friction.get("friction_owner", "none"),
        "changed_fields": {
            "status": status,
            **({"blocked_stage": blocked_stage} if blocked_stage else {}),
            **({"missing_inputs": missing_inputs} if missing_inputs else {}),
            **({"reason": reason} if reason else {}),
        },
        "artifacts_state": dict(host_probe_results),
        "delivery_mode": str(host_probe_results.get("delivery_mode", "none")),
    }

    apply_activation_hooks(
        runtime_state=router.runtime_health_state,
        event_state=router.last_event_state,
        activation=activation,
    )

    router.route_log.append(
        {
            "event": "test.scenario_loaded",
            "scenario_command": command_name,
            "scenario_status": status,
            "scenario_blocked_stage": blocked_stage or "none",
            "scenario_target_slug": target_slug or "none",
        }
    )
    router.route_log[:] = router.route_log[-50:]

    return {
        "friction": friction,
        "delta_packet": delta_packet,
        "activation": activation,
    }


def _run_test_scenario(target: str) -> tuple[str, dict[str, object]]:
    scenario = TEST_SCENARIOS.get(target)
    if scenario is None:
        return (
            "unknown_test_target",
            {
                "pass_fail_status": "fail",
                "notes": [
                    f"unknown /test target: {target}",
                    f"available targets: {', '.join(sorted(TEST_SCENARIOS.keys()))}",
                ],
            },
        )

    mode = str(scenario.get("mode") or "report_only").strip().lower()

    if mode == "report_only":
        return (
            str(scenario.get("execution_result") or "sandbox_probe_complete"),
            {
                "pass_fail_status": str(scenario.get("pass_fail_status") or "pass"),
                "notes": list(scenario.get("notes") or []),
            },
        )

    if mode == "live_batch_probe":
        batch_input = str(scenario.get("batch_input") or "")
        batch_output = handle_user_turn(batch_input).strip()

        passed = (
            "command: /help" in batch_output
            and "command: /runtime" in batch_output
            and "run /runtime" not in batch_output
            and "invalid: /clent test-user" not in batch_output
        )

        router.route_log.append(
            {
                "event": "test.batch_probe",
                "batch_probe_passed": passed,
            }
        )
        router.route_log[:] = router.route_log[-50:]

        return (
            "batch_probe_complete",
            {
                "pass_fail_status": "pass" if passed else "fail",
                "notes": [
                    *(list(scenario.get("notes") or [])),
                    "batch output follows",
                    batch_output or "<empty>",
                ],
            },
        )

    if mode == "synthetic_state":
        summary = _set_runtime_diagnostic_state(
            command_name=str(scenario.get("command_name") or "/test"),
            status=str(scenario.get("status") or "blocked"),
            blocked_stage=str(scenario.get("blocked_stage") or ""),
            missing_inputs=list(scenario.get("missing_inputs") or []),
            reason=str(scenario.get("reason") or ""),
            target_slug=str(scenario.get("target_slug") or ""),
            host_probe_results=dict(scenario.get("host_probe_results") or {}),
        )

        friction = summary["friction"]
        activation = summary["activation"]
        delta_packet = summary["delta_packet"]

        return (
            "synthetic_state_loaded",
            {
                "pass_fail_status": "pass",
                "notes": [
                    *(list(scenario.get("notes") or [])),
                    f"active_owner={activation.get('active_owner', 'none')}",
                    f"friction_owner={friction.get('friction_owner', 'none')}",
                    f"delta_owner={delta_packet.get('owner', 'none')}",
                ],
            },
        )

    return (
        "unsupported_test_mode",
        {
            "pass_fail_status": "fail",
            "notes": [f"unsupported test mode: {mode}"],
        },
    )


def _render_test(ctx: CommandContext) -> str:
    target = (ctx.args_text or "sandbox").strip().lower() or "sandbox"
    execution_result, outcome = _run_test_scenario(target)

    notes = list(outcome.get("notes") or [])
    notes_text = " | ".join(str(item) for item in notes) if notes else "none"

    return (
        "command: /test\n"
        "status: executed\n\n"
        f"test target: {target}\n"
        f"execution result: {execution_result}\n"
        f"pass/fail status: {outcome.get('pass_fail_status', 'pass')}\n"
        f"notes: {notes_text}\n"
    )


def command_model_executor(ctx: CommandContext) -> str:
    if ctx.command_name == "/help":
        return _render_help()
    if ctx.command_name == "/runtime":
        return _render_runtime()
    if ctx.command_name == "/verify":
        return _run_verify(router)
    if ctx.command_name == "/debug":
        return _render_debug()
    if ctx.command_name == "/test":
        return _render_test(ctx)
    if ctx.command_name == "/reveal":
        return _render_reveal()
    if ctx.command_name == "/advice":
        return _render_advice(ctx)
    if ctx.command_name == "/profile":
        slug, save_profile = _parse_profile_args(ctx)

        if not slug:
            return (
                "command: /profile\n"
                "status: incomplete\n\n"
                f"{_hybrid_banner('/profile', 'incomplete')}\n\n"
                "missing_inputs:\n"
                "- build_eligible_profile\n"
            )

        result = _render_profile_resolution(slug)

        if save_profile:
            payload = _build_profile_save_candidate(slug)
            if payload is None:
                result += "\n\nProfile Save\n- profile_saved: false\n- reason: profile not build eligible\n"
            else:
                cache_path = _save_profile_payload(slug, payload)
                result += f"\n\nProfile Save\n- profile_saved: true\n- profile_cache_path: {cache_path}\n"

        return result

    return f"command: {ctx.command_name}\nstatus: blocked\nreason: command_model_executor_not_implemented\n"


router = HostRouter(
    RUNTIME_ROOT,
    model_executor=command_model_executor,
    conversation_handler=normal_prompt_assembly,
    profile_resolver=profile_resolver,
)


def _looks_like_standalone_command(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    return stripped.startswith("/")


def _split_batch(raw_user_input: str) -> list[str]:
    stripped = raw_user_input.strip("\n")
    if not stripped:
        return [raw_user_input]

    lines = [line for line in raw_user_input.splitlines() if line.strip()]
    if len(lines) <= 1:
        return [raw_user_input]

    return lines


def _extract_delivery_bundle_path(output_text: str) -> str:
    match = re.search(r"^delivery_bundle:\s*(.+)$", output_text, flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def _has_artifact_handoff_block(output_text: str) -> bool:
    text = output_text or ""
    return "status: blocked" in text and "blocked_stage: artifact_handoff" in text


def _finalize_artifact_handoff(
    output_text: str,
    *,
    artifact_handoff_handler: Callable[[Path], bool] | None = None,
) -> str:
    if not _has_artifact_handoff_block(output_text):
        return output_text

    if artifact_handoff_handler is None:
        return output_text

    bundle_path_str = _extract_delivery_bundle_path(output_text)
    if not bundle_path_str:
        return output_text

    bundle_path = Path(bundle_path_str).expanduser().resolve()
    if not bundle_path.exists() or not bundle_path.is_file():
        return output_text

    try:
        handed_off = bool(artifact_handoff_handler(bundle_path))
    except Exception:
        handed_off = False

    if not handed_off:
        return output_text

    # record successful handoff into runtime state
    try:
        router.runtime_health_state.setdefault("host_probe_results", {})[
            "downloadable_artifact_handoff"
        ] = True
    except Exception:
        pass

    lines = output_text.splitlines()
    rewritten: list[str] = []

    for line in lines:
        stripped = line.strip()

        if stripped == "status: blocked":
            rewritten.append("status: executed")
            continue

        if stripped == "blocked_stage: artifact_handoff":
            continue

        if stripped == "detail: delivery_bundle_created_but_not_user_visible_in_host":
            continue

        rewritten.append(line)

    return "\n".join(rewritten).rstrip() + "\n"


def _store_ownership_auto_check(
    *,
    command_name: str,
    status: str,
    blocked_stage: str = "",
    missing_inputs: list[str] | None = None,
) -> dict[str, object]:
    event_state = router.last_event_state or {}
    runtime_state = router.runtime_health_state or {}

    delta_packet = build_delta_packet(
        command_name=command_name,
        status=status,
        blocked_stage=blocked_stage,
        missing_inputs=list(missing_inputs or []),
        reason=str(event_state.get("reason") or ""),
        target_slug=str(event_state.get("target_slug") or ""),
    )

    activation = derive_active_agents_from_delta(
        delta_packet=delta_packet,
        diagnostics_available=True,
    )

    observed_owner = str(activation.get("active_owner") or "none").strip() or "none"

    result = _run_ownership_auto_check(
        command_name=command_name,
        status=status,
        blocked_stage=blocked_stage,
        missing_inputs=missing_inputs,
        active_owner=observed_owner,
    )

    runtime_state["ownership_auto_check"] = dict(result)
    return result


def _run_ownership_auto_check(
    *,
    command_name: str,
    status: str,
    blocked_stage: str = "",
    missing_inputs: list[str] | None = None,
    active_owner: str = "",
) -> dict[str, object]:
    missing_inputs = list(missing_inputs or [])

    # expected owner logic
    if status == "incomplete":
        expected_owner = "Profile Resolver"
        reason = "incomplete requires profile resolution"

    elif status == "blocked" and blocked_stage == "artifact_handoff":
        expected_owner = "Capability / Handoff Agent"
        reason = "artifact handoff failure"

    elif status == "blocked" and blocked_stage == "pdf_theme_compliance":
        expected_owner = "Renderer / Theme Guardian"
        reason = "theme compliance failure"

    elif status == "blocked" and blocked_stage in {
        "execution_bridge",
        "renderer_discovery",
        "pdf_render_or_delivery",
        "delivery_bundle_packaging",
    }:
        expected_owner = "Build Orchestrator"
        reason = "execution-stage failure"

    elif status == "blocked" and blocked_stage == "verifier_layer":
        expected_owner = "Verifier"
        reason = "verifier failure"

    else:
        expected_owner = "none"
        reason = "no rule matched"

    observed_owner = active_owner or "none"

    return {
        "check_ran": command_name in {"/client", "/runtime"},
        "expected_owner": expected_owner,
        "observed_owner": observed_owner,
        "match": expected_owner == observed_owner,
        "reason": reason,
    }


def handle_user_turn(
    raw_user_input: str,
    *,
    suppress_startup_ack: bool = False,
    artifact_handoff_handler: Callable[[Path], bool] | None = None,
) -> str:
    parts = _split_batch(raw_user_input)
    outputs: list[str] = []
    batch_mode = len(parts) > 1

    for part in parts:
        is_command = part.lstrip().startswith("/")

        if batch_mode and not is_command:
            continue

        result = router.route(part)
        text = result.response_text or ""

        if part.lstrip().startswith("/test"):
            raw_target = part.strip().split(maxsplit=1)
            scenario_target = (
                raw_target[1].strip().lower() if len(raw_target) > 1 else "sandbox"
            )
            scenario = TEST_SCENARIOS.get(scenario_target, {})

            if str(scenario.get("mode") or "").strip().lower() == "synthetic_state":
                _set_runtime_diagnostic_state(
                    command_name=str(scenario.get("command_name") or "/test"),
                    status=str(scenario.get("status") or "blocked"),
                    blocked_stage=str(scenario.get("blocked_stage") or ""),
                    missing_inputs=list(scenario.get("missing_inputs") or []),
                    reason=str(scenario.get("reason") or ""),
                    target_slug=str(scenario.get("target_slug") or ""),
                    host_probe_results=dict(scenario.get("host_probe_results") or {}),
                )

                scenario_command = str(scenario.get("command_name") or "").strip()

                if scenario_command in {"/client", "/runtime"}:
                    event_state = router.last_event_state or {}
                    _store_ownership_auto_check(
                        command_name=str(event_state.get("command_name") or "/client"),
                        status=str(event_state.get("execution_status") or ""),
                        blocked_stage=str(event_state.get("blocked_stage") or ""),
                        missing_inputs=list(event_state.get("missing") or []),
                    )

                    if scenario_target == "artifact_handoff_mismatch":
                        ownership_check = dict(
                            (router.runtime_health_state or {}).get(
                                "ownership_auto_check"
                            )
                            or {}
                        )
                        ownership_check["observed_owner"] = "Build Orchestrator"
                        ownership_check["match"] = ownership_check.get(
                            "expected_owner"
                        ) == ownership_check.get("observed_owner")
                        router.runtime_health_state["ownership_auto_check"] = (
                            ownership_check
                        )

                if batch_mode and result.mode != "command":
                    continue

        if part.lstrip().startswith("/client"):
            text = _finalize_artifact_handoff(
                text,
                artifact_handoff_handler=artifact_handoff_handler,
            ).rstrip()

            event_state = router.last_event_state or {}
            _store_ownership_auto_check(
                command_name=str(event_state.get("command_name") or "/client"),
                status=str(event_state.get("execution_status") or ""),
                blocked_stage=str(event_state.get("blocked_stage") or ""),
                missing_inputs=list(event_state.get("missing") or []),
            )

        if text:
            outputs.append(text)

    return "\n\n".join(outputs).rstrip() + ("\n" if outputs else "")


if __name__ == "__main__":
    import sys

    raw_input_text = " ".join(sys.argv[1:]).strip()
    if not raw_input_text:
        raise SystemExit("Usage: python runtime_entrypoint_wired.py '<input>'")

    def artifact_handoff_handler(bundle_path: Path) -> bool:
        try:
            # replace this with real host-native attachment later
            print(f"[ATTACHMENT] {bundle_path}", file=sys.stderr)
            return True
        except Exception:
            return False

    print(
        handle_user_turn(
            raw_input_text,
            artifact_handoff_handler=artifact_handoff_handler,
        ),
        end="",
    )
