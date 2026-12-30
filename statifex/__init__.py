"""Statifex: Zero-dependency finite state machine engine for Python 3.12."""

from statifex.engine import StateMachine
from statifex.exceptions import (
    StatifexError,
    InvalidStateError,
    InvalidTransitionError,
    GuardViolationError,
)
from statifex.models import State, Transition, TransitionRecord

__version__ = "0.1.0"
__all__ = [
    "StateMachine",
    "State",
    "Transition",
    "TransitionRecord",
    "StatifexError",
    "InvalidStateError",
    "InvalidTransitionError",
    "GuardViolationError",
]
