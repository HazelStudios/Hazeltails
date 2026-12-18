from collections.abc import Callable

import pygame

from constants import SOUND_MENU_MOVE, SOUND_MENU_SELECT
from entities.player.loadout import Loadout
from scenes.base import Scene
from settings import KEY_DOWN, TITLE, WINDOW_SIZE
from system.patterns.event_queue import Event
from ui.settings import (
    GAME_TITLE_FONT_SIZE,
    HAZELNUT_ICON_PATH,
    MENU_BACKGROUND_PATH,
    MENU_DIVIDER_PADDING,
    MENU_MESSAGE_BOTTOM,
    MENU_MESSAGE_COLOR,
    SCREEN_TITLE_FONT_SIZE,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_SCALE,
    UI_TITLE_COLOR,
)
from ui.weapon_picker import WeaponPicker
from ui.widgets.assets import load_image
from ui.widgets.canvas import UICanvas
from ui.widgets.divider import build_divider
from ui.widgets.menu import Menu
from ui.widgets.menu_block import draw_menu_block
from ui.widgets.text import shadowed_text


class MenuScene(Scene):
    """One menu screen: the heading, the entries between two dividers, over the menu background"""
    message_bottom = MENU_MESSAGE_BOTTOM

    def __init__(self, menu: Menu, on_back: Callable[[], None] | None, loadout: Loadout, show_game_title: bool = False,):
        super().__init__()
        self.menu = menu
        self.on_back = on_back
        self.loadout = loadout
        self.picker = WeaponPicker(loadout)
        self.canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.background = pygame.transform.scale_by(load_image(MENU_BACKGROUND_PATH), UI_SCALE).convert()
        heading, size = (TITLE, GAME_TITLE_FONT_SIZE) if show_game_title else (menu.title, SCREEN_TITLE_FONT_SIZE)
        self.heading = shadowed_text(pygame.font.Font(UI_FONT_PATH, size), heading, UI_TITLE_COLOR)
        self.divider = build_divider(menu.width + 2 * MENU_DIVIDER_PADDING, load_image(HAZELNUT_ICON_PATH))
        self.message_font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        self.message = ""  # short notice under the entries, gone with the next key

    def handle_event(self, event: Event):
        if event.type != KEY_DOWN:
            return
        self.message = ""
        if event.is_press("menu_up"):
            self.sounds.append(SOUND_MENU_MOVE)
            self.menu.move(-1)
        elif event.is_press("menu_down"):
            self.sounds.append(SOUND_MENU_MOVE)
            self.menu.move(1)
        elif event.is_press("menu_select"):
            self.sounds.append(SOUND_MENU_SELECT)
            self.menu.activate()
        elif event.is_press("menu_back") and self.on_back is not None:
            self.sounds.append(SOUND_MENU_SELECT)
            self.on_back()
        elif event.is_press("change_weapon"):
            self.sounds.append(SOUND_MENU_MOVE)
            self.loadout.cycle()

    def update(self, dt):
        pass

    def render(self, surface):
        surface.blit(self.background, (0, 0))
        self.canvas.clear()
        canvas = self.canvas.surface
        draw_menu_block(canvas, self.heading, self.divider, self.menu)
        self.picker.draw(canvas)
        if self.message:
            text = shadowed_text(self.message_font, self.message, MENU_MESSAGE_COLOR)
            bottom = canvas.get_height() - self.message_bottom
            canvas.blit(text, text.get_rect(midbottom=(canvas.get_width() // 2, bottom)))
        self.canvas.present(surface)
