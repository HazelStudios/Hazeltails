"""State pattern: base state and the machine that changes between them"""
import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

class State:
    def __init__(self, name: Optional[str] = None):
        self.name: str = name or self.__class__.__name__

    def create_data(self) -> Any:
        """Fresh per-actor data for this state, created every time it is entered"""
        return None

    def enter(self, actor):
        logger.debug("Entering state: %s", self.name)

    def handle_command(self, actor, command, value=None):
        return None

    def update(self, actor, dt):
        return None

    def exit(self, actor):
        logger.debug("Exiting state: %s", self.name)

class FSM:
    def __init__(self, initial_state: State, transitions: Optional[dict] = None, actor = None):
        self.current = initial_state
        self.transitions = dict(transitions) if transitions is not None else {}
        self.data: Any = None
        if actor is not None:
            self.start(actor)

    def start(self, actor):
        """Enter the current state with fresh data"""
        self.data = self.current.create_data()
        self.current.enter(actor)

    def change_state(self, next_state: Optional[State], actor):
        if next_state is not None and next_state is not self.current:
            self.current.exit(actor)
            self.current = next_state
            self.start(actor)

    def add_transition(self, from_state: State, event, to_state: State):
        self.transitions[(from_state, event)] = to_state

    def trigger(self, event, actor):
        target = self.transitions.get((self.current, event))
        if target and target is not self.current:
            logger.debug("Transition: %s -> %s (event: '%s')", self.current.name, target.name, event)
            self.change_state(target, actor)

    def handle_command(self, actor, command, value=None):
        next_state = self.current.handle_command(actor, command, value)
        if next_state is not None:
            self.change_state(next_state, actor)

    def update(self, actor, dt):
        next_state = self.current.update(actor, dt)
        if next_state is not None:
            self.change_state(next_state, actor)
