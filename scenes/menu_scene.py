from collections.abc import Callable

import pygame

from entities.player.weapons import Loadout
from scenes.base import Scene
from settings import KEY_BINDINGS, TITLE, WINDOW_SIZE
from ui.assets import load_image
from ui.canvas import UICanvas
from ui.menu import Menu
from ui.settings import (
    GAME_TITLE_FONT_SIZE,
    HAZELNUT_ICON_PATH,
    MENU_BACKGROUND_PATH,
    MENU_DIVIDER_COLOR,
    MENU_DIVIDER_ICON_GAP,
    MENU_DIVIDER_PADDING,
    MENU_DIVIDER_THICKNESS,
    MENU_SECTION_GAP,
    SCREEN_TITLE_FONT_SIZE,
    UI_FONT_PATH,
    UI_SCALE,
    UI_TITLE_COLOR,
)
from ui.text import shadowed_text
from ui.weapon_picker import WeaponPicker


class MenuScene(Scene):
    """One menu screen: the heading, the entries between two dividers, over the menu background"""

    def __init__(self, menu: Menu, on_back: Callable[[], None], loadout: Loadout, show_game_title: bool = False):
        self.menu = menu
        self.on_back = on_back
        self.loadout = loadout
        self.picker = WeaponPicker(loadout)
        self.canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.background = pygame.transform.scale_by(load_image(MENU_BACKGROUND_PATH), UI_SCALE).convert()
        heading, size = (TITLE, GAME_TITLE_FONT_SIZE) if show_game_title else (menu.title, SCREEN_TITLE_FONT_SIZE)
        self.heading = shadowed_text(pygame.font.Font(UI_FONT_PATH, size), heading, UI_TITLE_COLOR)
        self.divider = self._build_divider(load_image(HAZELNUT_ICON_PATH))

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in KEY_BINDINGS["menu_up"]:
            self.menu.move(-1)
        elif event.key in KEY_BINDINGS["menu_down"]:
            self.menu.move(1)
        elif event.key in KEY_BINDINGS["menu_select"]:
            self.menu.activate()
        elif event.key in KEY_BINDINGS["menu_back"]:
            self.on_back()
        elif event.key in KEY_BINDINGS["change_weapon"]:
            self.loadout.cycle()

    def update(self, dt):
        pass

    def render(self, surface):
        surface.blit(self.background, (0, 0))
        self.canvas.clear()
        canvas = self.canvas.surface
        center_x = canvas.get_width() // 2
        divider_height = self.divider.get_height()
        block_height = (
            self.heading.get_height() + 2 * divider_height + self.menu.height + 3 * MENU_SECTION_GAP
        )
        y = (canvas.get_height() - block_height) // 2

        canvas.blit(self.heading, self.heading.get_rect(midtop=(center_x, y)))
        y += self.heading.get_height() + MENU_SECTION_GAP
        canvas.blit(self.divider, self.divider.get_rect(midtop=(center_x, y)))
        y += divider_height + MENU_SECTION_GAP
        self.menu.draw(canvas, center_x, y)
        y += self.menu.height + MENU_SECTION_GAP
        canvas.blit(self.divider, self.divider.get_rect(midtop=(center_x, y)))
        self.picker.draw(canvas)
        self.canvas.present(surface)

    def _build_divider(self, icon: pygame.Surface) -> pygame.Surface:
        width = self.menu.width + 2 * MENU_DIVIDER_PADDING
        divider = pygame.Surface((width, icon.get_height()), pygame.SRCALPHA)
        middle = divider.get_rect().centery
        gap = icon.get_width() // 2 + MENU_DIVIDER_ICON_GAP
        for start, end in ((0, width // 2 - gap), (width // 2 + gap, width)):
            divider.fill(MENU_DIVIDER_COLOR, (start, middle, end - start, MENU_DIVIDER_THICKNESS))
        divider.blit(icon, icon.get_rect(center=divider.get_rect().center))
        return divider
