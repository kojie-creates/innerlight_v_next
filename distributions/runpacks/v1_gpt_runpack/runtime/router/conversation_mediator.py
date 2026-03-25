"""
InnerLight Conversation Mediation Layer v1

Implements the pre-model mediation pipeline defined in:
  canonical/router/conversation_mediation_contract.md

Pipeline steps (applied in order before model generation):
  1. Runtime State Context Injection
  2. Agent Activation Gating
  3. OS Persona Constraints

Scope boundary:
  - Governs non-command input only.
  - Does not modify command routing, command validation, or slash-command dispatch.
  - Does not implement full agent orchestration, multi-step conversation workflows,
    or persistent memory/state management.
  - This is a minimal v1 implementation aligned to contract Section 4 and 8.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Optional

JSONDict = dict[str, Any]


@dataclass
class MediationContext:
    """
    Output of the v1 mediation pipeline.

    Carries the resolved OS context that must be in place before the model
    generates a response to non-command input.
    """

    # Step 1: injected runtime state fields (active and resolved only)
    runtime_state: JSONDict = field(default_factory=dict)

    # Step 2: agent activation gate output
    agent_activation_resolved: bool = False
    active_agent: str = ""

    # Step 3: OS-level persona constraints
    persona_constraints: JSONDict = field(default_factory=dict)

    # Sentinel: confirms mediation was applied (replaces bare passthrough marker)
    mediation_applied: bool = True


class ConversationMediator:
    """
    Minimal v1 InnerLight OS conversation mediation layer.

    Applies the three ordered steps from the conversation_mediation_contract
    before non-command input reaches the model.  Each step is bounded and
    explicit; none may be skipped or delegated to the model.
    """

    def mediate(
        self,
        raw_input: str,
        *,
        runtime_health_state: Optional[JSONDict] = None,
        host_environment: Optional[JSONDict] = None,
    ) -> MediationContext:
        """
        Execute the full mediation pipeline and return a MediationContext.

        This method does not call the conversation handler or the model.
        Downstream code is responsible for forwarding the enriched context
        to whatever generates the response.

        Args:
            raw_input: The non-command user message (passed for future use;
                       not modified by mediation).
            runtime_health_state: Current OS runtime health dict from HostRouter.
            host_environment: Resolved host environment dict from HostRouter.

        Returns:
            MediationContext with all three mediation steps applied.
        """
        health = runtime_health_state or {}
        env = host_environment or {}

        ctx = MediationContext()

        # Step 1 — Runtime State Context Injection
        ctx = self._inject_runtime_state(ctx, health)

        # Step 2 — Agent Activation Gating
        ctx = self._resolve_agent_activation(ctx, health)

        # Step 3 — OS Persona Constraints
        ctx = self._apply_persona_constraints(ctx, env)

        return ctx

    # ------------------------------------------------------------------
    # Step 1: Runtime State Context Injection
    # ------------------------------------------------------------------

    def _inject_runtime_state(
        self, ctx: MediationContext, health: JSONDict
    ) -> MediationContext:
        """
        Inject currently active and resolved runtime state into the mediation context.

        Contract rule: inject only state that is active and resolved.
        Do not inject stale, expired, or unresolved state.
        """
        injected: JSONDict = {}

        # Core runtime identity — included only when resolved (non-empty,
        # non-placeholder values).
        _UNRESOLVED = {"", "host_unspecified", "default", "none"}
        for key in (
            "runtime_fingerprint",
            "runtime_build",
            "runtime_run_id",
            "runtime_model_host",
            "runtime_adapter",
            "runtime_kernel_profile",
            "runtime_loop",
            "command_layer",
        ):
            value = health.get(key)
            if value and value not in _UNRESOLVED:
                injected[key] = value

        # Last successful command context — relevant when a command recently
        # completed and conversation follows immediately.
        last_cmd = health.get("last_successful_command")
        if last_cmd:
            injected["last_successful_command"] = last_cmd

        ctx.runtime_state = injected
        return ctx

    # ------------------------------------------------------------------
    # Step 2: Agent Activation Gating
    # ------------------------------------------------------------------

    def _resolve_agent_activation(
        self, ctx: MediationContext, health: JSONDict
    ) -> MediationContext:
        """
        Determine whether a specialized agent is currently active.

        Contract rule: activation is determined by OS state only — not inferred
        from conversational content.  Unresolved agent context must not silently
        default to base mode without an explicit decision.

        v1 reads `multi_agent_execution` from runtime health state as the
        OS-level agent activation indicator.
        """
        multi_agent = health.get("multi_agent_execution", "disabled")
        _INACTIVE = {"disabled", "", None}

        active_agent = "" if multi_agent in _INACTIVE else str(multi_agent)

        ctx.active_agent = active_agent
        ctx.agent_activation_resolved = True
        return ctx

    # ------------------------------------------------------------------
    # Step 3: OS Persona Constraints
    # ------------------------------------------------------------------

    def _apply_persona_constraints(
        self, ctx: MediationContext, env: JSONDict
    ) -> MediationContext:
        """
        Derive and record OS-level persona constraints for the current context.

        Contract rule: constraints are OS-level, not model-level.  They must
        be applied before model generation and must not vary based on
        conversational tone or user pressure.  OS identity must be preserved
        across all non-command turns.
        """
        constraints: JSONDict = {}

        # Host / adapter identity
        host = env.get("host") or env.get("model_host", "")
        if host:
            constraints["host"] = str(host)

        # Delivery mode shapes scope constraints
        delivery_mode = env.get("delivery_mode", "")
        if delivery_mode:
            constraints["delivery_mode"] = str(delivery_mode)

        # OS identity constraint — always present; must survive all turns
        constraints["os_identity"] = "InnerLight"

        ctx.persona_constraints = constraints
        return ctx
