"""
WQ-100/WQ-104 — Runtime enforcement module.
"""
from .mutation_registry import (
    REGISTERED_MUTATIONS,
    UnregisteredMutationError,
    assert_mutation_registered,
)

__all__ = [
    "REGISTERED_MUTATIONS",
    "UnregisteredMutationError",
    "assert_mutation_registered",
]
