from collections.abc import Callable
from dataclasses import dataclass

import pygame

from ui.settings import (
    MENU_ITEM_HEIGHT,
    MENU_MARKER_LEFT,
    MENU_MARKER_RIGHT,
    MENU_MARKER_GAP,
    UI_DISABLED_COLOR,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
)
from ui.widgets.text import shadowed_text


@dataclass
class MenuItem:
    label: str
    action: Callable[[], None] | None = None
    enabled: bool = True  # disabled items are shown dim and skipped by the selection


class Menu:
    """Vertical list of items with a selection that skips the disabled ones"""

    def __init__(self, title: str, items: list[MenuItem]):
        self.title = title
        self.items = items
        self.select_first()
        self.font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)

    @property
    def width(self) -> int:
        return max(self.font.size(item.label)[0] for item in self.items) + 2 * self.marker_width

    @property
    def height(self) -> int:
        return (len(self.items) - 1) * MENU_ITEM_HEIGHT + self.font.get_height()

    def select_first(self) -> None:
        self.index = self._next_enabled(-1, 1)

    @property
    def marker_width(self) -> int:
        """Room a marker takes on one side of a selected entry"""
        return self.font.size(MENU_MARKER_LEFT)[0] + MENU_MARKER_GAP

    def move(self, step: int) -> None:
        self.index = self._next_enabled(self.index, step)

    def activate(self) -> None:
        item = self.items[self.index]
        if item.enabled and item.action is not None:
            item.action()

    def draw(self, surface: pygame.Surface, center_x: int, top: int) -> None:
        for index in range(len(self.items)):
            self.draw_item(surface, index, midtop=(center_x, top + index * MENU_ITEM_HEIGHT))

    def draw_item(self, surface: pygame.Surface, index: int, **position) -> None:
        """One entry on its own, placed like a pygame rect (midtop=..., topleft=...)"""
        item = self.items[index]
        selected = index == self.index
        color = UI_DISABLED_COLOR if not item.enabled else UI_TITLE_COLOR if selected else UI_TEXT_COLOR
        label = shadowed_text(self.font, item.label, color)
        rect = label.get_rect(**position)
        surface.blit(label, rect)
        if selected:
            left = shadowed_text(self.font, MENU_MARKER_LEFT, color)
            right = shadowed_text(self.font, MENU_MARKER_RIGHT, color)
            surface.blit(left, left.get_rect(topright=(rect.left - MENU_MARKER_GAP, rect.top)))
            surface.blit(right, (rect.right + MENU_MARKER_GAP, rect.top))

    def _next_enabled(self, start: int, step: int) -> int:
        count = len(self.items)
        for offset in range(1, count + 1):
            index = (start + step * offset) % count
            if self.items[index].enabled:
                return index
        return max(start, 0)
