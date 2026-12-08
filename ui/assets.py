from pathlib import Path

import pygame

TINT_BASE_GRAY = 128


def load_image(path: Path):
    return pygame.image.load(path).convert_alpha()


def tint(image: pygame.Surface, color: tuple[int, int, int]):
    """Copy of a grayscale image where middle gray becomes the color, darker is shadow and lighter is shine"""
    tinted = image.copy()
    base = pygame.Color(color)
    for x in range(image.get_width()):
        for y in range(image.get_height()):
            gray, _, _, alpha = image.get_at((x, y))
            if gray <= TINT_BASE_GRAY:
                pixel = pygame.Color(0, 0, 0).lerp(base, gray / TINT_BASE_GRAY)
            else:
                pixel = base.lerp((255, 255, 255), (gray - TINT_BASE_GRAY) / (255 - TINT_BASE_GRAY))
            pixel.a = alpha
            tinted.set_at((x, y), pixel)
    return tinted
