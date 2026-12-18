import time
from collections.abc import Callable

import pygame

from constants import SOUND_MENU_MOVE, SOUND_MENU_SELECT
from settings import KEY_BINDINGS, WINDOW_SIZE
from ui.assets import load_image
from ui.divider import build_divider
from ui.menu import Menu, MenuItem
from ui.menu_block import draw_menu_block
from ui.settings import (
    END_SCREEN_INPUT_DELAY,
    END_SCREEN_MAIN_MENU_LABEL,
    END_SCREEN_OVERLAY_ALPHA,
    END_SCREEN_TITLE_FONT_SIZE,
    HAZELNUT_ICON_PATH,
    MENU_DIVIDER_PADDING,
    UI_FONT_PATH,
    UI_OUTLINE_COLOR,
    UI_SCALE,
)
from ui.text import shadowed_text


class EndScreen:
    """Game over or win: title and entries between two dividers, over the dimmed level"""

    def __init__(
        self,
        title: str,
        color: tuple[int, int, int],
        first_item: MenuItem,
        on_main_menu: Callable[[], None],
        play_sound: Callable[[str], None],
    ):
        self.on_main_menu = on_main_menu
        self.play_sound = play_sound
        self.menu = Menu(title, [first_item, MenuItem(END_SCREEN_MAIN_MENU_LABEL, on_main_menu)])
        font = pygame.font.Font(UI_FONT_PATH, END_SCREEN_TITLE_FONT_SIZE)
        self.title = shadowed_text(font, title, color)
        self.divider = build_divider(self.menu.width + 2 * MENU_DIVIDER_PADDING, load_image(HAZELNUT_ICON_PATH))
        self.overlay = pygame.Surface((WINDOW_SIZE[0] // UI_SCALE, WINDOW_SIZE[1] // UI_SCALE), pygame.SRCALPHA)
        self.overlay.fill((*UI_OUTLINE_COLOR, END_SCREEN_OVERLAY_ALPHA))
        self.opened_at = 0.0

    def open(self) -> None:
        self.menu.select_first()
        self.opened_at = time.monotonic()

    def handle_event(self, event: str) -> None:
        if time.monotonic() - self.opened_at < END_SCREEN_INPUT_DELAY:
            return
        if event in KEY_BINDINGS["menu_up"]:
            self.play_sound(SOUND_MENU_MOVE)
            self.menu.move(-1)
        elif event in KEY_BINDINGS["menu_down"]:
            self.play_sound(SOUND_MENU_MOVE)
            self.menu.move(1)
        elif event in KEY_BINDINGS["menu_select"]:
            self.play_sound(SOUND_MENU_SELECT)
            self.menu.activate()
        elif event in KEY_BINDINGS["menu_back"]:
            self.play_sound(SOUND_MENU_SELECT)
            self.on_main_menu()

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.overlay, (0, 0))
        draw_menu_block(surface, self.title, self.divider, self.menu)
