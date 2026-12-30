# Statifex

> Zero-dependency finite state machine, guard policy, and transition audit engine for Python 3.12.

Statifex provides a lightweight, type-safe finite state machine (FSM) engine for managing complex state transitions, enforcing guard policies, executing state lifecycle callbacks, and maintaining immutable transition audit records.

## Features

- **Declarative States & Transitions**: Explicit state topology with initial and terminal state enforcement.
- **Guard Policy Engine**: Prevent unauthorized or invalid transitions based on runtime payload predicates.
- **Lifecycle Hooks**: Attach `on_enter`, `on_exit`, and `on_transition` callbacks with contextual parameter passing.
- **Transition Audit Log**: Track full history of executed transitions with UTC timestamps and custom event payloads.
- **Schema Export**: Inspect state graph definitions and runtime status programmatically.
- **Zero External Dependencies**: Built entirely with Python 3.12 standard library.

## Installation

```bash
pip install statifex
```

## Usage Example

```python
from statifex import StateMachine, GuardViolationError

# Initialize state machine
fsm = StateMachine(name="order_workflow")

# Define states
fsm.add_state("draft", is_initial=True)
fsm.add_state("pending_payment")
fsm.add_state("fulfilled", is_final=True)

# Guard condition
def payment_valid(machine, amount=0, **kwargs):
    return amount > 0

# Define transitions
fsm.add_transition("draft", "submit", "pending_payment")
fsm.add_transition("pending_payment", "pay", "fulfilled", guard=payment_valid)

# Trigger transitions
fsm.trigger("submit")
print(fsm.current_state.name)  # "pending_payment"

# Trigger guard-protected transition
fsm.trigger("pay", amount=100)
print(fsm.current_state.name)  # "fulfilled"
```

## Testing

Run the unit test suite using `unittest`:

```bash
python -m unittest discover -v
```
