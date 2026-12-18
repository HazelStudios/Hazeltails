from pathlib import Path

import pygame

def load_image(path: Path):
    return pygame.image.load(path).convert_alpha()
