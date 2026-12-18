import pygame

from ui.settings import (
    MENU_MARKER_GAP,
    MENU_MARKER_LEFT,
    MENU_MARKER_RIGHT,
    PICKER_UNAVAILABLE_MARK,
    ROOM_CARD_BORDER,
    ROOM_CARD_BORDER_COLOR,
    ROOM_CARD_COLOR,
    ROOM_CARD_ICON_TOP,
    ROOM_CARD_LOCAL_COLOR,
    ROOM_CARD_TITLE_TOP,
    ROOM_CARD_WEAPON_TOP,
    ROOM_WAITING_TEXT,
    UI_DISABLED_COLOR,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
)
from ui.widgets.text import shadowed_text


def draw_player_card(
    surface: pygame.Surface, rect: pygame.Rect, font: pygame.font.Font, title: str, local: bool, occupied: bool
) -> None:
    """Frame and title of one player, or the empty slot"""
    card = pygame.Surface(rect.size, pygame.SRCALPHA)
    card.fill(ROOM_CARD_COLOR)
    color = ROOM_CARD_LOCAL_COLOR if local else ROOM_CARD_BORDER_COLOR
    pygame.draw.rect(card, color, card.get_rect(), ROOM_CARD_BORDER)
    surface.blit(card, rect)
    heading = shadowed_text(font, title, UI_TEXT_COLOR if occupied else UI_DISABLED_COLOR)
    surface.blit(heading, heading.get_rect(midtop=(rect.centerx, rect.top + ROOM_CARD_TITLE_TOP)))
    if not occupied:
        waiting = shadowed_text(font, ROOM_WAITING_TEXT, UI_DISABLED_COLOR)
        surface.blit(waiting, waiting.get_rect(midtop=(rect.centerx, rect.top + ROOM_CARD_WEAPON_TOP)))


def draw_card_weapon(
    surface: pygame.Surface, rect: pygame.Rect, font: pygame.font.Font, icon: pygame.Surface | None, selected: bool
) -> None:
    """Icon of the weapon, between the menu markers while it is the selected entry"""
    if icon is None:
        icon = shadowed_text(font, PICKER_UNAVAILABLE_MARK, UI_DISABLED_COLOR)
    area = icon.get_rect(midtop=(rect.centerx, rect.top + ROOM_CARD_ICON_TOP))
    surface.blit(icon, area)
    if selected:
        left = shadowed_text(font, MENU_MARKER_LEFT, UI_TITLE_COLOR)
        right = shadowed_text(font, MENU_MARKER_RIGHT, UI_TITLE_COLOR)
        surface.blit(left, left.get_rect(midright=(area.left - MENU_MARKER_GAP, area.centery)))
        surface.blit(right, right.get_rect(midleft=(area.right + MENU_MARKER_GAP, area.centery)))
