import pygame

from ui.settings import (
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
)
from ui.text import shadowed_text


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


def draw_card_weapon(surface: pygame.Surface, rect: pygame.Rect, icon: pygame.Surface | None) -> None:
    if icon is not None:
        surface.blit(icon, icon.get_rect(midtop=(rect.centerx, rect.top + ROOM_CARD_ICON_TOP)))
