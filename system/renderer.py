import pygame

from scenes.base import Scene
from settings import TITLE, WINDOW_SIZE
from ui.settings import HAZELNUT_ICON_PATH, WINDOW_ICON_SCALE


class Renderer:
    """Own the display; each scene decides what to draw on it"""

    def __init__(self):
        icon = pygame.image.load(HAZELNUT_ICON_PATH)
        pygame.display.set_icon(pygame.transform.scale_by(icon, WINDOW_ICON_SCALE))
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(TITLE)

    def render(self, scene) -> None:
        scene.render(self.screen)
        pygame.display.flip()
