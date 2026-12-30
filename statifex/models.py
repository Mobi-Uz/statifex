"""Data structures for states, transitions, and audit trail records."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable

GuardCallback = Callable[..., bool]
ActionCallback = Callable[..., None]


@dataclass(frozen=True)
class State:
    """Represents a discrete state within a state machine graph."""

    name: str
    is_initial: bool = False
    is_final: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name or not isinstance(self.name, str):
            raise ValueError("State name must be a non-empty string.")


@dataclass
class Transition:
    """Defines a valid directed state edge triggered by a named event."""

    source: str
    event: str
    target: str
    guard: GuardCallback | None = None
    on_transition: ActionCallback | None = None
    description: str = ""


@dataclass(frozen=True)
class TransitionRecord:
    """Immutable log entry recording an executed state transition."""

    source: str
    event: str
    target: str
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    payload: dict[str, Any] = field(default_factory=dict)
