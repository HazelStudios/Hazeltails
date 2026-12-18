import pygame

from settings import FOCUS_LOST, KEY_DOWN, KEY_UP, MOUSE_BUTTONS, WINDOW_CLOSED
from system.patterns.event_queue import Event, EventQueue


def pump(queue: EventQueue) -> None:
    """The only place that reads pygame events, they become game events on the queue"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            queue.push(Event(WINDOW_CLOSED))
        elif event.type == pygame.WINDOWFOCUSLOST:
            queue.push(Event(FOCUS_LOST))
        elif event.type in (pygame.KEYDOWN, pygame.KEYUP):
            queue.push(Event(KEY_DOWN if event.type == pygame.KEYDOWN else KEY_UP, pygame.key.name(event.key)))
        elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP) and event.button in MOUSE_BUTTONS:
            kind = KEY_DOWN if event.type == pygame.MOUSEBUTTONDOWN else KEY_UP
            queue.push(Event(kind, MOUSE_BUTTONS[event.button]))


def is_keyboard_key(name):
    try:
        pygame.key.key_code(name)
    except ValueError:
        return False
    return True
