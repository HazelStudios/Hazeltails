import pygame

from ui.settings import END_SCREEN_RESULT_GAP, MENU_SECTION_GAP
from ui.widgets.menu import Menu


def draw_menu_block(
    surface: pygame.Surface,
    heading: pygame.Surface,
    divider: pygame.Surface,
    menu: Menu,
    lines: list[pygame.Surface] = (),  # under the heading
) -> None:
    """Heading, its lines and the entries between two dividers, centered on the surface"""
    center_x = surface.get_width() // 2
    divider_height = divider.get_height()
    lines_height = sum(line.get_height() + END_SCREEN_RESULT_GAP for line in lines)
    block_height = heading.get_height() + lines_height + 2 * divider_height + menu.height + 3 * MENU_SECTION_GAP
    y = (surface.get_height() - block_height) // 2

    surface.blit(heading, heading.get_rect(midtop=(center_x, y)))
    y += heading.get_height() + MENU_SECTION_GAP
    for line in lines:
        surface.blit(line, line.get_rect(midtop=(center_x, y)))
        y += line.get_height() + END_SCREEN_RESULT_GAP
    surface.blit(divider, divider.get_rect(midtop=(center_x, y)))
    y += divider_height + MENU_SECTION_GAP
    menu.draw(surface, center_x, y)
    y += menu.height + MENU_SECTION_GAP
    surface.blit(divider, divider.get_rect(midtop=(center_x, y)))
