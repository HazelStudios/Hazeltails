"""Event Queue pattern: keys and network messages wait here until the scene handles them"""
from dataclasses import dataclass

from settings import EVENT_QUEUE_SIZE, KEY_BINDINGS, KEY_DOWN, NET_LOST, NET_MESSAGE


@dataclass(frozen=True)
class Event:
    type: str
    key: str = ""  # name of the key or mouse button
    message: dict | None = None  # network message

    def is_press(self, action: str) -> bool:
        return self.type == KEY_DOWN and self.key in KEY_BINDINGS[action]


class EventQueue:
    """Ring buffer between whoever sends events and the scene that handles them, the oldest is dropped when full"""

    def __init__(self, capacity: int = EVENT_QUEUE_SIZE):
        self._events: list[Event | None] = [None] * capacity
        self._head = 0
        self._count = 0

    def push(self, event: Event) -> None:
        capacity = len(self._events)
        if self._count == capacity:
            self._head = (self._head + 1) % capacity
            self._count -= 1
        self._events[(self._head + self._count) % capacity] = event
        self._count += 1

    def poll(self) -> Event | None:
        if self._count == 0:
            return None
        event = self._events[self._head]
        self._events[self._head] = None
        self._head = (self._head + 1) % len(self._events)
        self._count -= 1
        return event


def pump_connection(client, queue: EventQueue) -> None:
    """Messages of a room connection become events, and so does its loss, once"""
    for message in client.poll():
        queue.push(Event(NET_MESSAGE, message=message))
    if client.lost:
        client.close()
        queue.push(Event(NET_LOST))
