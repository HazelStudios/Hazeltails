import pygame

from ui.menu import Menu
from ui.settings import MENU_SECTION_GAP


def draw_menu_block(surface: pygame.Surface, heading: pygame.Surface, divider: pygame.Surface, menu: Menu) -> None:
    """Heading and the entries between two dividers, centered on the surface"""
    center_x = surface.get_width() // 2
    divider_height = divider.get_height()
    block_height = heading.get_height() + 2 * divider_height + menu.height + 3 * MENU_SECTION_GAP
    y = (surface.get_height() - block_height) // 2

    surface.blit(heading, heading.get_rect(midtop=(center_x, y)))
    y += heading.get_height() + MENU_SECTION_GAP
    surface.blit(divider, divider.get_rect(midtop=(center_x, y)))
    y += divider_height + MENU_SECTION_GAP
    menu.draw(surface, center_x, y)
    y += menu.height + MENU_SECTION_GAP
    surface.blit(divider, divider.get_rect(midtop=(center_x, y)))
