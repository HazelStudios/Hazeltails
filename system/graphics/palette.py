import pygame

TINT_BASE_GRAY = 128


def tint_grays(image, color: tuple[int, int, int]) -> pygame.Surface:
    """Neutral pixels take the color"""
    tinted = image.copy()
    base = pygame.Color(color)
    for x in range(image.get_width()):
        for y in range(image.get_height()):
            red, green, blue, alpha = image.get_at((x, y))
            if alpha == 0 or not red == green == blue: # If not a gray pixel, continue
                continue
            if red <= TINT_BASE_GRAY:
                pixel = pygame.Color(0, 0, 0).lerp(base, red / TINT_BASE_GRAY) # Darker color
            else:
                pixel = base.lerp((255, 255, 255), (red - TINT_BASE_GRAY) / (255 - TINT_BASE_GRAY)) # Lighter color
            pixel.a = alpha
            tinted.set_at((x, y), pixel)
    return tinted
