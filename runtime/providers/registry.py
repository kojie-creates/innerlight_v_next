from __future__ import annotations

"""
InnerLight provider registry.

Single source of truth for:
  - known providers
  - adapter string per provider
  - fallback/default behavior

Design intent:
  - Adding a new provider = one change here, nothing else breaks
  - Returns a structured ProviderRecord so 5b can extend without registry redesign
  - 5a uses only .adapter; future phases may use .model_required, .policy, etc.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderRecord:
    """
    Structured record for a single provider entry.

    Frozen so records are safe to cache and pass around.
    Designed to extend cleanly for Phase 5b policy fields.
    """
    provider: str   # canonical provider name, lowercase (e.g. "gpt", "claude")
    adapter: str    # adapter string used in runtime state (e.g. "generic+gpt")


# ---------------------------------------------------------------------------
# Known providers
# ---------------------------------------------------------------------------
# Add new providers here only. Nothing else needs to change.
# Keys are lowercase canonical provider names matching INNERLIGHT_HOST values.

_REGISTRY: dict[str, ProviderRecord] = {
    "gpt":      ProviderRecord(provider="gpt",      adapter="generic+gpt"),
    "claude":   ProviderRecord(provider="claude",   adapter="generic+claude"),
    "grok":     ProviderRecord(provider="grok",     adapter="generic+grok"),
    "gemini":   ProviderRecord(provider="gemini",   adapter="generic+gemini"),
    "copilot":  ProviderRecord(provider="copilot",  adapter="generic+copilot"),
    "deepseek": ProviderRecord(provider="deepseek", adapter="generic+deepseek"),
}

# Fallback record — used when provider is unknown or unspecified.
# Never raises, never returns None.
_FALLBACK = ProviderRecord(provider="host_unspecified", adapter="generic+host")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def lookup(provider: str) -> ProviderRecord:
    """
    Return the ProviderRecord for a given provider name.

    Normalises input to lowercase and strips whitespace.
    Returns the fallback record for unknown or empty providers.
    """
    key = str(provider or "").strip().lower()
    return _REGISTRY.get(key, _FALLBACK)


def adapter_for(provider: str) -> str:
    """
    Convenience accessor — returns just the adapter string.

    Replaces the inline hardcoded mapping in _runtime_adapter_for_host().
    """
    return lookup(provider).adapter


def known_providers() -> list[str]:
    """Return sorted list of known provider names."""
    return sorted(_REGISTRY.keys())
