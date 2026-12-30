"""Core StateMachine implementation for Statifex."""

from typing import Any
from statifex.exceptions import (
    GuardViolationError,
    InvalidStateError,
    InvalidTransitionError,
    StatifexError,
)
from statifex.models import ActionCallback, GuardCallback, State, Transition, TransitionRecord


class StateMachine:
    """Finite State Machine engine supporting state tracking, guards, and hooks."""

    def __init__(self, name: str = "default") -> None:
        self.name: str = name
        self._states: dict[str, State] = {}
        self._transitions: dict[tuple[str, str], Transition] = {}
        self._current_state: State | None = None
        self._history: list[TransitionRecord] = []
        self._on_enter_hooks: dict[str, list[ActionCallback]] = {}
        self._on_exit_hooks: dict[str, list[ActionCallback]] = {}

    @property
    def current_state(self) -> State:
        """Return the active current state."""
        if self._current_state is None:
            raise InvalidStateError("State machine has not been initialized with an initial state.")
        return self._current_state

    @property
    def history(self) -> list[TransitionRecord]:
        """Return a copy of the transition execution history."""
        return list(self._history)

    def add_state(
        self,
        name: str,
        is_initial: bool = False,
        is_final: bool = False,
        metadata: dict[str, Any] | None = None,
    ) -> "StateMachine":
        """Register a new state in the state machine definition."""
        if name in self._states:
            raise StatifexError(f"State '{name}' already exists in state machine '{self.name}'.")

        state = State(
            name=name,
            is_initial=is_initial,
            is_final=is_final,
            metadata=metadata or {},
        )

        if is_initial:
            for existing in self._states.values():
                if existing.is_initial:
                    raise StatifexError(
                        f"Cannot set '{name}' as initial state. State '{existing.name}' is already initial."
                    )
            self._current_state = state

        self._states[name] = state
        return self

    def add_transition(
        self,
        source: str,
        event: str,
        target: str,
        guard: GuardCallback | None = None,
        on_transition: ActionCallback | None = None,
        description: str = "",
    ) -> "StateMachine":
        """Define a permissible transition from source state to target state on event."""
        if source not in self._states:
            raise InvalidStateError(f"Source state '{source}' is not registered.")
        if target not in self._states:
            raise InvalidStateError(f"Target state '{target}' is not registered.")

        key = (source, event)
        if key in self._transitions:
            raise StatifexError(
                f"Transition for event '{event}' from state '{source}' is already registered."
            )

        self._transitions[key] = Transition(
            source=source,
            event=event,
            target=target,
            guard=guard,
            on_transition=on_transition,
            description=description,
        )
        return self

    def on_enter(self, state_name: str, callback: ActionCallback) -> "StateMachine":
        """Register an action callback executed when entering state_name."""
        if state_name not in self._states:
            raise InvalidStateError(f"State '{state_name}' is not registered.")
        self._on_enter_hooks.setdefault(state_name, []).append(callback)
        return self

    def on_exit(self, state_name: str, callback: ActionCallback) -> "StateMachine":
        """Register an action callback executed when exiting state_name."""
        if state_name not in self._states:
            raise InvalidStateError(f"State '{state_name}' is not registered.")
        self._on_exit_hooks.setdefault(state_name, []).append(callback)
        return self

    def can_trigger(self, event: str, **payload: Any) -> bool:
        """Check if an event can be triggered from current state without errors."""
        if self._current_state is None:
            return False
        key = (self._current_state.name, event)
        if key not in self._transitions:
            return False

        transition = self._transitions[key]
        if transition.guard is not None:
            try:
                return bool(transition.guard(self, **payload))
            except Exception:
                return False
        return True

    def trigger(self, event: str, **payload: Any) -> State:
        """Trigger an event to perform a state transition."""
        if self._current_state is None:
            raise InvalidStateError("State machine has no active current state.")

        if self._current_state.is_final:
            raise InvalidTransitionError(
                f"Cannot trigger event '{event}' from final state '{self._current_state.name}'."
            )

        key = (self._current_state.name, event)
        if key not in self._transitions:
            raise InvalidTransitionError(
                f"No transition defined for event '{event}' from state '{self._current_state.name}'."
            )

        transition = self._transitions[key]

        if transition.guard is not None:
            try:
                guard_passed = transition.guard(self, **payload)
            except Exception as exc:
                raise GuardViolationError(
                    f"Guard policy for transition '{event}' raised error: {exc}"
                ) from exc

            if not guard_passed:
                raise GuardViolationError(
                    f"Guard policy for transition '{event}' evaluated to False."
                )

        old_state = self._current_state
        new_state = self._states[transition.target]

        for exit_hook in self._on_exit_hooks.get(old_state.name, []):
            exit_hook(self, old_state.name, new_state.name, **payload)

        if transition.on_transition is not None:
            transition.on_transition(self, old_state.name, event, new_state.name, **payload)

        self._current_state = new_state

        for enter_hook in self._on_enter_hooks.get(new_state.name, []):
            enter_hook(self, old_state.name, new_state.name, **payload)

        record = TransitionRecord(
            source=old_state.name,
            event=event,
            target=new_state.name,
            payload=dict(payload),
        )
        self._history.append(record)

        return self._current_state

    def export_schema(self) -> dict[str, Any]:
        """Export the structural configuration and execution status as a dictionary."""
        return {
            "name": self.name,
            "current_state": self._current_state.name if self._current_state else None,
            "states": [
                {
                    "name": s.name,
                    "is_initial": s.is_initial,
                    "is_final": s.is_final,
                    "metadata": s.metadata,
                }
                for s in self._states.values()
            ],
            "transitions": [
                {
                    "source": t.source,
                    "event": t.event,
                    "target": t.target,
                    "description": t.description,
                    "has_guard": t.guard is not None,
                }
                for t in self._transitions.values()
            ],
            "history_count": len(self._history),
        }
