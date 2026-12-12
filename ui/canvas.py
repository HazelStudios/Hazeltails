import pygame


class UICanvas:
    """Low resolution layer drawn over the scene, so all the UI shares one pixel size"""

    def __init__(self, window_size: tuple[int, int], scale: int):
        width, height = window_size
        self.scale = scale
        self.surface = pygame.Surface((width // scale, height // scale), pygame.SRCALPHA)

    def clear(self):
        self.surface.fill((0, 0, 0, 0))

    def present(self, target, area: pygame.Rect | None = None):
        """Scale only the area in use when it is known"""
        area = area or self.surface.get_rect()
        image = pygame.transform.scale_by(self.surface.subsurface(area), self.scale)
        target.blit(image, (area.x * self.scale, area.y * self.scale))
