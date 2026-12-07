import pygame


class UICanvas:
    """Low resolution layer drawn over the scene, so all the UI shares one pixel size"""

    def __init__(self, window_size: tuple[int, int], scale: int):
        width, height = window_size
        self.scale = scale
        self.surface = pygame.Surface((width // scale, height // scale), pygame.SRCALPHA)

    def clear(self):
        self.surface.fill((0, 0, 0, 0))

    def present(self, target):
        target.blit(pygame.transform.scale_by(self.surface, self.scale), (0, 0))
