import pygame

from system.patterns.event_queue import Event
from ui.settings import (
    TEXT_INPUT_BLINK_TIME,
    TEXT_INPUT_BORDER,
    TEXT_INPUT_BORDER_COLOR,
    TEXT_INPUT_COLOR,
    TEXT_INPUT_CURSOR,
    TEXT_INPUT_FONT_SIZE,
    TEXT_INPUT_PADDING,
    UI_FONT_PATH,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
)
from ui.widgets.text import shadowed_text


def key_character(name: str) -> str:
    """Upper case character a key name types, empty for the keys that type none; keypad digits count as digits"""
    if len(name) == 3 and name[0] == "[" and name[1].isdigit() and name[2] == "]":
        name = name[1] # numpad digits are like [1], [2], etc.
    return name.upper() if len(name) == 1 else ""


class TextInput:
    """One line of upper case text limited to an alphabet, shown in groups"""

    def __init__(self, alphabet: str, max_length: int, group: int, separator: str):
        self.alphabet = alphabet
        self.max_length = max_length
        self.group = group
        self.separator = separator
        self.text = ""  # without separators
        self.blink = 0.0
        self.font = pygame.font.Font(UI_FONT_PATH, TEXT_INPUT_FONT_SIZE)
        separators = (max_length - 1) // group
        widest = max(self.font.size(character)[0] for character in alphabet)
        width = widest * (max_length + separators + 1) + 2 * TEXT_INPUT_PADDING
        self.size = (width, self.font.get_height() + 2 * TEXT_INPUT_PADDING)

    @property
    def display_text(self) -> str:
        return self.separator.join(
            self.text[start:start + self.group] for start in range(0, len(self.text), self.group))

    def handle_event(self, event: Event) -> None:
        if event.is_press("text_erase"):
            self.text = self.text[:-1]
        else:
            character = key_character(event.key)
            if character in self.alphabet and len(self.text) < self.max_length:
                self.text += character
        self.blink = 0.0

    def update(self, dt: float) -> None:
        self.blink = (self.blink + dt) % (2 * TEXT_INPUT_BLINK_TIME)

    def draw(self, surface: pygame.Surface, center_x: int, top: int) -> None:
        box = pygame.Surface(self.size, pygame.SRCALPHA)
        box.fill(TEXT_INPUT_COLOR)
        pygame.draw.rect(box, TEXT_INPUT_BORDER_COLOR, box.get_rect(), TEXT_INPUT_BORDER)
        x = TEXT_INPUT_PADDING
        if self.text:
            text = shadowed_text(self.font, self.display_text, UI_TEXT_COLOR)
            box.blit(text, (x, TEXT_INPUT_PADDING))
            x += self.font.size(self.display_text)[0]
        if self.blink < TEXT_INPUT_BLINK_TIME and len(self.text) < self.max_length:
            box.blit(shadowed_text(self.font, TEXT_INPUT_CURSOR, UI_TITLE_COLOR), (x, TEXT_INPUT_PADDING))
        surface.blit(box, box.get_rect(midtop=(center_x, top)))
