from collections.abc import Callable

import pygame

from settings import KEY_BINDINGS, WINDOW_SIZE
from ui.assets import load_image
from ui.divider import build_divider
from ui.menu import Menu, MenuItem
from ui.settings import (
    GAME_OVER_MAIN_MENU_LABEL,
    GAME_OVER_OVERLAY_ALPHA,
    GAME_OVER_RETRY_LABEL,
    GAME_OVER_TITLE,
    GAME_OVER_TITLE_COLOR,
    GAME_OVER_TITLE_FONT_SIZE,
    HAZELNUT_ICON_PATH,
    MENU_DIVIDER_PADDING,
    MENU_SECTION_GAP,
    UI_FONT_PATH,
    UI_OUTLINE_COLOR,
    UI_SCALE,
)
from ui.text import shadowed_text


class GameOverScreen:
    """Title and entries between two dividers, over the dimmed level"""

    def __init__(self, on_retry: Callable[[], None], on_main_menu: Callable[[], None]):
        self.on_main_menu = on_main_menu
        self.on_retry = on_retry
        self.menu = Menu(GAME_OVER_TITLE, [
            MenuItem(GAME_OVER_RETRY_LABEL, on_retry),
            MenuItem(GAME_OVER_MAIN_MENU_LABEL, on_main_menu),
        ])
        font = pygame.font.Font(UI_FONT_PATH, GAME_OVER_TITLE_FONT_SIZE)
        self.title = shadowed_text(font, GAME_OVER_TITLE, GAME_OVER_TITLE_COLOR)
        self.divider = build_divider(self.menu.width + 2 * MENU_DIVIDER_PADDING, load_image(HAZELNUT_ICON_PATH))
        self.overlay = pygame.Surface((WINDOW_SIZE[0] // UI_SCALE, WINDOW_SIZE[1] // UI_SCALE), pygame.SRCALPHA)
        self.overlay.fill((*UI_OUTLINE_COLOR, GAME_OVER_OVERLAY_ALPHA))
        self.is_open = False

    def open(self) -> None:
        self.menu.index = 0
        self.is_open = True

    def close(self) -> None:
        self.is_open = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key in KEY_BINDINGS["menu_up"]:
            self.menu.move(-1)
        elif event.key in KEY_BINDINGS["menu_down"]:
            self.menu.move(1)
        elif event.key in KEY_BINDINGS["menu_select"]:
            self.menu.activate()
        elif event.key in KEY_BINDINGS["menu_back"]:
            self.on_main_menu()
        elif event.key in KEY_BINDINGS["restart"]:
            self.on_retry()

    def draw(self, surface: pygame.Surface) -> None:
        if not self.is_open:
            return
        surface.blit(self.overlay, (0, 0))
        center_x = surface.get_width() // 2
        divider_height = self.divider.get_height()
        block_height = (
            self.title.get_height() + 2 * divider_height + self.menu.height + 3 * MENU_SECTION_GAP
        )
        y = (surface.get_height() - block_height) // 2

        surface.blit(self.title, self.title.get_rect(midtop=(center_x, y)))
        y += self.title.get_height() + MENU_SECTION_GAP
        surface.blit(self.divider, self.divider.get_rect(midtop=(center_x, y)))
        y += divider_height + MENU_SECTION_GAP
        self.menu.draw(surface, center_x, y)
        y += self.menu.height + MENU_SECTION_GAP
        surface.blit(self.divider, self.divider.get_rect(midtop=(center_x, y)))
