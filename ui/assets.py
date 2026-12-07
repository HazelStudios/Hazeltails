from pathlib import Path

import pygame


def load_image(path: Path):
    return pygame.image.load(path).convert_alpha()


def tint(image: pygame.Surface, color: tuple[int, int, int]):
    """Copy of a grayscale image where white becomes the given color"""
    tinted = image.copy()
    tinted.fill(color, special_flags=pygame.BLEND_RGB_MULT)
    return tinted
