import pygame

TINT_BASE_GRAY = 128


def tint_grays(image: pygame.Surface, color: tuple[int, int, int]) -> pygame.Surface:
    """Copy where only neutral pixels take the color, black and white stay"""
    tinted = image.copy()
    base = pygame.Color(color)
    for x in range(image.get_width()):
        for y in range(image.get_height()):
            red, green, blue, alpha = image.get_at((x, y))
            if alpha == 0 or not red == green == blue:
                continue
            if red <= TINT_BASE_GRAY:
                pixel = pygame.Color(0, 0, 0).lerp(base, red / TINT_BASE_GRAY)
            else:
                pixel = base.lerp((255, 255, 255), (red - TINT_BASE_GRAY) / (255 - TINT_BASE_GRAY))
            pixel.a = alpha
            tinted.set_at((x, y), pixel)
    return tinted
