from collections.abc import Callable

import pygame

from scenes.base import Scene
from settings import KEY_BINDINGS, TITLE, WINDOW_SIZE
from ui.canvas import UICanvas
from ui.menu import Menu
from ui.settings import GAME_TITLE_FONT_SIZE, GAME_TITLE_TOP, MENU_BELOW_TITLE_OFFSET, UI_FONT_PATH, UI_SCALE, UI_TITLE_COLOR
from world.settings import BACKGROUND_COLOR


class MenuScene(Scene):
    """One menu screen on a plain background, the game title is shown above the main menu only"""

    def __init__(self, menu: Menu, on_back: Callable[[], None], show_game_title: bool = False):
        self.menu = menu
        self.on_back = on_back
        self.canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.game_title = None
        if show_game_title:
            font = pygame.font.Font(UI_FONT_PATH, GAME_TITLE_FONT_SIZE)
            self.game_title = font.render(TITLE, False, UI_TITLE_COLOR)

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

    def update(self, dt):
        pass

    def render(self, surface):
        surface.fill(BACKGROUND_COLOR)
        self.canvas.clear()
        center = self.canvas.surface.get_rect().center
        if self.game_title is not None:
            width = self.canvas.surface.get_width()
            self.canvas.surface.blit(self.game_title, self.game_title.get_rect(midtop=(width // 2, GAME_TITLE_TOP)))
            center = (center[0], center[1] + MENU_BELOW_TITLE_OFFSET)
        self.menu.draw(self.canvas.surface, center)
        self.canvas.present(surface)
