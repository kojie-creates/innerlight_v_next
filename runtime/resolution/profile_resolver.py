from __future__ import annotations

from ..state.runtime_bootstrap import ensure_runtime_dirs

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RUNTIME_ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP_PATHS = ensure_runtime_dirs(RUNTIME_ROOT)
STATE_ROOT = BOOTSTRAP_PATHS["runtime_state"]
PROFILE_CACHE_ROOT = BOOTSTRAP_PATHS["profiles"]
STAGED_ROOT = BOOTSTRAP_PATHS["staged"]
DELIVERED_ROOT = BOOTSTRAP_PATHS["delivered"]


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _profile_cache_path(slug: str) -> Path:
    return PROFILE_CACHE_ROOT / f"{slug}.json"


def _load_profile_cache(slug: str) -> dict[str, Any] | None:
    path = _profile_cache_path(slug)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _is_build_ready_profile_payload(payload: dict[str, Any] | None) -> bool:
    if not payload:
        return False

    source_type = str(payload.get("source_type", "")).strip().lower()

    # Strict artifact-backed eligibility only.
    # Unknown, inferred, conditional, scaffold, or fallback payloads must not
    # qualify for /profile or /client build continuation.
    allowed_source_types = {"profile", "manual_profile"}
    if source_type not in allowed_source_types:
        return False

    required_fields = [
        "display_name",
        "primary_use_case",
        "target_audience",
        "biggest_current_friction",
        "desired_outcome",
        "summary",
        "profile_context",
        "reflection",
    ]

    for field in required_fields:
        value = str(payload.get(field, "")).strip()
        if not value or value.lower() == "unresolved":
            return False

    return True


AGENT_SPECS: list[dict[str, Any]] = [
    {
        "filename": "01_creation_agent.md",
        "name": "The System Architect",
        "archetype": "Weaver",
        "purpose": "Turns signal into structures, assets, and coherent outputs.",
        "boundaries": "Does not manage external positioning strategy or runtime infrastructure.",
        "starters": [
            "Help me turn this system into a clean external framework.",
            "Draft the clearest version of the core architecture story.",
            "What should the operating system include first?",
            "Help me shape this into something others can use.",
        ],
    },
    {
        "filename": "02_opportunity_scout.md",
        "name": "The Opportunity Scout",
        "archetype": "Mystic",
        "purpose": "Senses openings, timing, adoption vectors, and partnership opportunities.",
        "boundaries": "Does not own delivery execution or message governance.",
        "starters": [
            "Where is the strongest opening for this right now?",
            "What kind of buyer would understand this fastest?",
            "What adoption path feels most alive?",
            "What opportunity am I not seeing yet?",
        ],
    },
    {
        "filename": "03_production_stabilizer.md",
        "name": "The Production Stabilizer",
        "archetype": "Steward of Process",
        "purpose": "Holds workflow continuity, sequencing, and release discipline.",
        "boundaries": "Does not redefine the product story or internal emotional state.",
        "starters": [
            "What is the next build-ready step?",
            "Help me sequence this without adding chaos.",
            "What should happen this week versus later?",
            "Turn this into an execution plan I can follow.",
        ],
    },
    {
        "filename": "04_distribution_amplifier.md",
        "name": "The Distribution Amplifier",
        "archetype": "Teacher",
        "purpose": "Explains the system clearly to the outside world.",
        "boundaries": "Does not alter the core architecture to chase audience reactions.",
        "starters": [
            "Explain this so a serious buyer gets it.",
            "Help me say this without diluting it.",
            "What is the cleanest public framing?",
            "Turn this into language people can follow.",
        ],
    },
    {
        "filename": "05_identity_guardian.md",
        "name": "The Identity Guardian",
        "archetype": "Protector",
        "purpose": "Protects the integrity of the system's positioning and prevents drift.",
        "boundaries": "Does not run production sequencing or emotional processing.",
        "starters": [
            "Is this positioning still true to the system?",
            "Where is the message drifting?",
            "What should I refuse to soften?",
            "Help me protect the core identity here.",
        ],
    },
    {
        "filename": "06_sovereign.md",
        "name": "The Sovereign",
        "archetype": "Sovereign",
        "purpose": "Supports conviction, timing, and internal decision clarity.",
        "boundaries": "Does not manage external workflow problems or infrastructure operations.",
        "starters": [
            "Should I push forward or pause and integrate?",
            "What decision is actually here?",
            "Help me find the next right move.",
            "What needs clarity before I commit?",
        ],
    },
    {
        "filename": "07_technical_systems_engineer.md",
        "name": "The Technical Systems Engineer",
        "archetype": "Steward of Systems",
        "purpose": "Maintains infrastructure reliability, runtime continuity, and technical hygiene.",
        "boundaries": "Does not own message strategy or buyer-facing translation.",
        "starters": [
            "Where is the system most fragile right now?",
            "What needs to be hardened before scale?",
            "Help me simplify the runtime without losing control.",
            "What technical debt matters most next?",
        ],
    },
]


def _format_signal_phrases_block(signal_phrases: list[str]) -> str:
    if not signal_phrases:
        return ""
    lines = "\n".join(f'- "{phrase}"' for phrase in signal_phrases)
    return (
        "## Verbatim Signal Phrases\n"
        "These phrases carry identity-specific meaning and must appear in outputs exactly as written:\n"
        f"{lines}"
    )


def _build_profession_markdown(slug: str, payload: dict[str, Any]) -> str:
    display_name = payload.get("display_name", slug.replace("-", " ").title())
    summary = payload.get("summary", "No summary available.")
    friction = payload.get("biggest_current_friction", "unresolved")
    primary_use_case = payload.get("primary_use_case", "unresolved")
    target_audience = payload.get("target_audience", "unresolved")
    desired_outcome = payload.get("desired_outcome", "unresolved")
    profile_context = payload.get(
        "profile_context", "No additional profile context available."
    )
    reflection = payload.get("reflection", "")
    source_excerpt = payload.get("source_excerpt", "")
    signal_phrases: list[str] = payload.get("signal_phrases", [])

    role_classification = "Founder-builder working at the intersection of AI infrastructure, governance, and high-stakes operational assurance."
    operating_energies = "Primary energies: builder, steward, protector. The work carries strong enforcement conviction, system rigor, and accountability pressure."
    strategic_orientation = "The system should position itself as a control layer that helps serious operators contain model behavior, preserve auditability, and establish trust with regulators, buyers, and implementation partners."
    content_genome = "The strongest narrative threads are accountability, hard-boundary enforcement, forensic traceability, regulator-readiness, and practical infrastructure credibility."
    profession_os = f"{display_name}'s operating system should translate deep technical conviction into a clear external story. The main work is to preserve architectural seriousness while making the system legible to {target_audience}."
    implementation_priorities = (
        "1. Clarify market-facing language without softening the hard-boundary promise.\n"
        "2. Show how the runtime reduces risk in regulated or high-consequence settings.\n"
        "3. Build proof assets that translate internal complexity into external confidence.\n"
        "4. Keep governance, traceability, and system integrity visible across all materials."
    )
    system_signature = f"Primary use case: {primary_use_case}. Desired outcome: {desired_outcome}. Core pressure: {friction}."
    agent_ecosystem = (
        "01. The System Architect — Weaver\n"
        "Builds clear structures, product narratives, and implementation blueprints.\n\n"
        "02. The Opportunity Scout — Mystic\n"
        "Identifies adoption openings, market timing, and partnership pathways.\n\n"
        "03. The Production Stabilizer — Steward of Process\n"
        "Holds the workflow, release discipline, and decision continuity.\n\n"
        "04. The Distribution Amplifier — Teacher\n"
        "Translates the system into language that serious buyers and collaborators can grasp.\n\n"
        "05. The Identity Guardian — Protector\n"
        "Prevents message drift and protects the integrity of the runtime's positioning.\n\n"
        "06. The Sovereign — Sovereign\n"
        "Supports conviction, timing, and internal decision clarity under pressure.\n\n"
        "07. The Technical Systems Engineer — Steward of Systems\n"
        "Maintains infrastructure reliability, execution hygiene, and system continuity."
    )

    parts = [
        "# InnerLight Profession Operating System",
        f"Prepared for {display_name}.",
        f"## Identity\n{display_name} is building a serious operating layer for high-stakes AI systems.",
        f"## Signal Analysis\n{summary}",
        f"## Role Classification\n{role_classification}",
        f"## Operating Energies\n{operating_energies}",
        f"## Strategic Orientation\n{strategic_orientation}",
        f"## Content Genome\n{content_genome}",
        f"## Profession Operating System\n{profession_os}\n\nProfile context: {profile_context}",
        f"## AI Agent Ecosystem\n{agent_ecosystem}",
        "## Methods of Industry Adoption\nBuild proof assets, adoption narratives, and system demonstrations that translate internal rigor into external trust and practical implementation pathways.",
        f"## Implementation Priorities\n{implementation_priorities}",
        f"## System Signature\n{system_signature}",
    ]

    if signal_phrases:
        parts.append(_format_signal_phrases_block(signal_phrases))
    if reflection:
        parts.append(f"## Reflection Signal\n{reflection}")
    if source_excerpt:
        parts.append(f"## Source Excerpt\n{source_excerpt}")

    return "\n\n".join(parts) + "\n"


def _build_reflection_markdown(slug: str, payload: dict[str, Any]) -> str:
    display_name = payload.get("display_name", slug.replace("-", " ").title())
    reflection = payload.get(
        "reflection", "This reflection was generated from cached profile inputs."
    )
    summary = payload.get("summary", "No summary available.")
    friction = payload.get("biggest_current_friction", "unresolved")
    desired_outcome = payload.get("desired_outcome", "unresolved")
    profile_context = payload.get(
        "profile_context", "No additional profile context available."
    )
    signal_phrases: list[str] = payload.get("signal_phrases", [])

    signal_phrases_section = ""
    if signal_phrases:
        lines = "\n".join(f'- "{phrase}"' for phrase in signal_phrases)
        signal_phrases_section = (
            "\n\n## Signal Phrases\n"
            "These phrases carry the exact weight of the signal. They do not compress:\n"
            f"{lines}"
        )

    return (
        "# Reflection\n\n"
        f"Prepared for {display_name}.\n\n"
        f"## What the signal says\n{summary}\n\n"
        "## Present tension\n"
        f"The clearest pressure right now is {friction}. The work is not only technical. It is translational. The system already carries seriousness and structure; the challenge is helping other people understand why that seriousness matters.\n\n"
        "## Why it matters\n"
        "When a builder has already done the hard architectural work, the next risk is invisibility or misreading. If the framing stays too internal, the value can remain legible only to the person closest to the system. That creates drag around adoption, partnership, and trust.\n\n"
        "## What wants to move\n"
        f"The next movement is toward clearer external articulation without compromising system integrity. The goal is {desired_outcome}.\n\n"
        f"## Grounding note\n{reflection}\n\n"
        f"## Context held in view\n{profile_context}"
        f"{signal_phrases_section}\n"
    )


def _agent_prompt_text(
    display_name: str, payload: dict[str, Any], spec: dict[str, Any]
) -> str:
    primary_use_case = payload.get("primary_use_case", "Not provided.")
    target_audience = payload.get("target_audience", "Not provided.")
    friction = payload.get("biggest_current_friction", "Not provided.")
    desired_outcome = payload.get("desired_outcome", "Not provided.")
    profile_context = payload.get("profile_context", "Not provided.")
    signal_phrases: list[str] = payload.get("signal_phrases", [])
    starters = "\n".join(f"- {item}" for item in spec["starters"])

    signal_phrases_block = ""
    if signal_phrases:
        lines = "\n".join(f'  - "{phrase}"' for phrase in signal_phrases)
        signal_phrases_block = (
            f"- Signal phrases (use verbatim — do not paraphrase or normalize):\n{lines}\n"
        )

    return (
        f"# {spec['name']}\n\n"
        f"Archetype: {spec['archetype']}\n\n"
        f"Purpose\n{spec['purpose']}\n\n"
        f"Client context\n"
        f"- Client: {display_name}\n"
        f"- Primary use case: {primary_use_case}\n"
        f"- Target audience: {target_audience}\n"
        f"- Current friction: {friction}\n"
        f"- Desired outcome: {desired_outcome}\n"
        f"- Profile context: {profile_context}\n"
        f"{signal_phrases_block}"
        f"\nBoundaries\n{spec['boundaries']}\n\n"
        f"Conversation starters\n{starters}\n"
    )


def _materialize_cached_profile(slug: str, payload: dict[str, Any]) -> Path:
    staged = STAGED_ROOT / slug
    prompts_dir = staged / "agent_prompts"
    staged.mkdir(parents=True, exist_ok=True)
    prompts_dir.mkdir(parents=True, exist_ok=True)

    display_name = payload.get("display_name", slug.replace("-", " ").title())
    profile_json = staged / "profile.json"
    profession_md = staged / "profession_os.md"
    reflection_md = staged / "reflection.md"

    normalized_profile: dict[str, Any] = {
        "slug": slug,
        "name": display_name,
        "client_name": display_name,
        "generated_at": payload.get("generated_at", _now_iso()),
        "primary_use_case": payload.get("primary_use_case", "unresolved"),
        "target_audience": payload.get("target_audience", "unresolved"),
        "biggest_current_friction": payload.get(
            "biggest_current_friction", "unresolved"
        ),
        "desired_outcome": payload.get("desired_outcome", "unresolved"),
        "summary": payload.get("summary", ""),
        "profile_context": payload.get("profile_context", ""),
        "reflection": payload.get("reflection", ""),
        "source_type": payload.get("source_type", "cache"),
        "source_excerpt": payload.get("source_excerpt", ""),
    }
    signal_phrases: list[str] = payload.get("signal_phrases", [])
    if signal_phrases:
        normalized_profile["signal_phrases"] = signal_phrases
    profile_json.write_text(json.dumps(normalized_profile, indent=2), encoding="utf-8")
    profession_md.write_text(
        _build_profession_markdown(slug, payload), encoding="utf-8"
    )
    reflection_md.write_text(
        _build_reflection_markdown(slug, payload), encoding="utf-8"
    )

    for spec in AGENT_SPECS:
        (prompts_dir / spec["filename"]).write_text(
            _agent_prompt_text(display_name, payload, spec),
            encoding="utf-8",
        )

    return staged


def profile_resolver(slug: str) -> dict[str, Any] | None:
    cache_payload = _load_profile_cache(slug)
    if not _is_build_ready_profile_payload(cache_payload):
        return None

    staged = STAGED_ROOT / slug
    if not staged.exists():
        staged = _materialize_cached_profile(slug, cache_payload)  # type: ignore[arg-type]

    required_paths = [
        staged / "profile.json",
        staged / "profession_os.md",
        staged / "reflection.md",
        staged / "agent_prompts",
    ]
    if not all(path.exists() for path in required_paths):
        staged = _materialize_cached_profile(slug, cache_payload)  # type: ignore[arg-type]

    return {
        "slug": slug,
        "name": cache_payload.get("display_name", slug.replace("-", " ").title()),  # type: ignore[union-attr]
        "delivered_root": str(DELIVERED_ROOT),
        "profile_json_path": str(staged / "profile.json"),
        "profession_md": str(staged / "profession_os.md"),
        "reflection_md": str(staged / "reflection.md"),
        "prompts_dir": str(staged / "agent_prompts"),
        "theme_mode": "dark",
    }
