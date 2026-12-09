from collections.abc import Callable
from dataclasses import dataclass

import pygame

from ui.assets import load_image
from ui.panel import build_panel
from ui.settings import (
    MENU_ITEM_HEIGHT,
    MENU_MARKER,
    MENU_MARKER_GAP,
    MENU_MIN_WIDTH,
    MENU_PADDING,
    MENU_TITLE_GAP,
    PANEL_CORNER_SIZE,
    PANEL_PATH,
    UI_DISABLED_COLOR,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
)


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
        self.index = self._next_enabled(-1, 1)
        self.font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        self.panel = self._build_panel()

    def move(self, step: int) -> None:
        self.index = self._next_enabled(self.index, step)

    def activate(self) -> None:
        item = self.items[self.index]
        if item.enabled and item.action is not None:
            item.action()

    def draw(self, surface: pygame.Surface, center: tuple[int, int]) -> None:
        rect = self.panel.get_rect(center=center)
        surface.blit(self.panel, rect)
        title = self.font.render(self.title, False, UI_TITLE_COLOR)
        surface.blit(title, title.get_rect(midtop=(rect.centerx, rect.top + MENU_PADDING)))
        marker_width = self.font.size(MENU_MARKER)[0] + MENU_MARKER_GAP
        top = rect.top + self._items_top()
        for index, item in enumerate(self.items):
            selected = index == self.index
            color = UI_DISABLED_COLOR if not item.enabled else UI_TITLE_COLOR if selected else UI_TEXT_COLOR
            position = (rect.left + MENU_PADDING, top + index * MENU_ITEM_HEIGHT)
            if selected:
                surface.blit(self.font.render(MENU_MARKER, False, color), position)
            surface.blit(self.font.render(item.label, False, color), (position[0] + marker_width, position[1]))

    def _next_enabled(self, start: int, step: int) -> int:
        count = len(self.items)
        for offset in range(1, count + 1):
            index = (start + step * offset) % count
            if self.items[index].enabled:
                return index
        return max(start, 0)

    def _items_top(self) -> int:
        return MENU_PADDING + self.font.get_height() + MENU_TITLE_GAP

    def _build_panel(self) -> pygame.Surface:
        marker_width = self.font.size(MENU_MARKER)[0] + MENU_MARKER_GAP
        content = max(
            [self.font.size(self.title)[0]] + [marker_width + self.font.size(item.label)[0] for item in self.items]
        )
        width = max(MENU_MIN_WIDTH, 2 * MENU_PADDING + content)
        height = self._items_top() + (len(self.items) - 1) * MENU_ITEM_HEIGHT + self.font.get_height() + MENU_PADDING
        return build_panel(load_image(PANEL_PATH), (width, height), PANEL_CORNER_SIZE)
