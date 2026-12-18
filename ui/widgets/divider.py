import pygame

from ui.settings import MENU_DIVIDER_COLOR, MENU_DIVIDER_ICON_GAP, MENU_DIVIDER_THICKNESS


def build_divider(width: int, icon: pygame.Surface) -> pygame.Surface:
    """Horizontal line broken in the middle by an icon"""
    divider = pygame.Surface((width, icon.get_height()), pygame.SRCALPHA)
    middle = divider.get_rect().centery
    gap = icon.get_width() // 2 + MENU_DIVIDER_ICON_GAP
    for start, end in ((0, width // 2 - gap), (width // 2 + gap, width)):
        divider.fill(MENU_DIVIDER_COLOR, (start, middle, end - start, MENU_DIVIDER_THICKNESS))
    divider.blit(icon, icon.get_rect(center=divider.get_rect().center))
    return divider
