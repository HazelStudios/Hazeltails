"""Null Object pattern: takes the place of the network session when there is only one player"""
from system.input.input_handler import InputState
from system.patterns.event_queue import Event, EventQueue
from ui.settings import MENU_PAUSES_GAME


class LocalSession:
    """Single player: no one to wait for, no remote input, nothing to send, and the menu can pause"""

    ready = True
    guest_left = False
    pauses = MENU_PAUSES_GAME

    def poll(self, queue: EventQueue) -> None:
        pass

    def handle_event(self, event: Event) -> None:
        pass

    def remote_inputs(self) -> list[InputState]:
        return []

    def send(self, build_snapshot) -> None:
        pass

    def close(self) -> None:
        pass
