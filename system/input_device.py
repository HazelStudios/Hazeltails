import pygame

from settings import FOCUS_LOST, MOUSE_LEFT, MOUSE_RIGHT, WINDOW_CLOSED


def read_events() -> list[str]:
    """Names of the keys and buttons pressed since the last call, and of what happened to the window"""
    events = []
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            events.append(WINDOW_CLOSED)
        elif event.type == pygame.WINDOWFOCUSLOST:
            events.append(FOCUS_LOST)
        elif event.type == pygame.KEYDOWN:
            events.append(pygame.key.name(event.key))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            events.append(MOUSE_LEFT)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            events.append(MOUSE_RIGHT)
    return events


def is_keyboard_key(name):
    try:
        pygame.key.key_code(name)
    except ValueError:
        return False
    return True


def is_held(name):
    """True while that key or button is down"""
    left, _, right = pygame.mouse.get_pressed()
    if name == MOUSE_LEFT:
        return left
    if name == MOUSE_RIGHT:
        return right
    return pygame.key.get_pressed()[pygame.key.key_code(name)]
