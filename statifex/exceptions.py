"""Exception hierarchy for Statifex."""


class StatifexError(Exception):
    """Base exception for all Statifex runtime errors."""


class InvalidStateError(StatifexError):
    """Raised when an unknown, duplicate, or unconfigured state is referenced."""


class InvalidTransitionError(StatifexError):
    """Raised when an invalid state transition is attempted."""


class GuardViolationError(StatifexError):
    """Raised when a transition guard policy condition evaluates to False or fails."""
