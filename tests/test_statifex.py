"""Unit tests for Statifex state machine engine."""

import unittest
from statifex import (
    StateMachine,
    StatifexError,
    InvalidStateError,
    InvalidTransitionError,
    GuardViolationError,
)


class TestStatifexEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.fsm = StateMachine("order_flow")
        self.fsm.add_state("created", is_initial=True)
        self.fsm.add_state("paid")
        self.fsm.add_state("shipped")
        self.fsm.add_state("completed", is_final=True)
        self.fsm.add_state("cancelled", is_final=True)

    def test_initial_state_resolution(self) -> None:
        self.assertEqual(self.fsm.current_state.name, "created")

    def test_duplicate_state_prevention(self) -> None:
        with self.assertRaises(StatifexError):
            self.fsm.add_state("created")

    def test_multiple_initial_state_prevention(self) -> None:
        with self.assertRaises(StatifexError):
            self.fsm.add_state("draft", is_initial=True)

    def test_unregistered_transition_states(self) -> None:
        with self.assertRaises(InvalidStateError):
            self.fsm.add_transition("unknown_state", "pay", "paid")

    def test_successful_transition_and_history(self) -> None:
        self.fsm.add_transition("created", "pay", "paid")
        state = self.fsm.trigger("pay")
        self.assertEqual(state.name, "paid")
        self.assertEqual(self.fsm.current_state.name, "paid")
        self.assertEqual(len(self.fsm.history), 1)
        self.assertEqual(self.fsm.history[0].source, "created")
        self.assertEqual(self.fsm.history[0].event, "pay")
        self.assertEqual(self.fsm.history[0].target, "paid")

    def test_invalid_event_trigger(self) -> None:
        self.fsm.add_transition("created", "pay", "paid")
        with self.assertRaises(InvalidTransitionError):
            self.fsm.trigger("ship")

    def test_guard_condition_evaluation(self) -> None:
        def guard_policy(fsm, amount: int = 0, **kwargs) -> bool:
            return amount >= 100

        self.fsm.add_transition("created", "pay", "paid", guard=guard_policy)
        self.assertTrue(self.fsm.can_trigger("pay", amount=150))
        self.assertFalse(self.fsm.can_trigger("pay", amount=50))

        with self.assertRaises(GuardViolationError):
            self.fsm.trigger("pay", amount=50)

        state = self.fsm.trigger("pay", amount=120)
        self.assertEqual(state.name, "paid")

    def test_lifecycle_hooks_execution_order(self) -> None:
        events: list[str] = []

        def on_exit_created(fsm, source, target, **payload):
            events.append(f"exit:{source}")

        def on_enter_paid(fsm, source, target, **payload):
            events.append(f"enter:{target}")

        def on_trans(fsm, source, event, target, **payload):
            events.append(f"trans:{event}")

        self.fsm.add_transition("created", "pay", "paid", on_transition=on_trans)
        self.fsm.on_exit("created", on_exit_created)
        self.fsm.on_enter("paid", on_enter_paid)

        self.fsm.trigger("pay")
        self.assertEqual(events, ["exit:created", "trans:pay", "enter:paid"])

    def test_final_state_blocks_further_transitions(self) -> None:
        self.fsm.add_transition("created", "cancel", "cancelled")
        self.fsm.trigger("cancel")
        self.assertTrue(self.fsm.current_state.is_final)

        with self.assertRaises(InvalidTransitionError):
            self.fsm.trigger("cancel")

    def test_schema_export(self) -> None:
        self.fsm.add_transition("created", "pay", "paid")
        schema = self.fsm.export_schema()
        self.assertEqual(schema["name"], "order_flow")
        self.assertEqual(schema["current_state"], "created")
        self.assertEqual(len(schema["states"]), 5)
        self.assertEqual(len(schema["transitions"]), 1)


if __name__ == "__main__":
    unittest.main()
