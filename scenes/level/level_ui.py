from collections.abc import Callable

import pygame

from constants import PLAYER_GONE
from entities.player.loadout import WeaponEntry
from entities.player.settings import PLAYER_COLORS
from scenes.level.level_view import PlayerStatus
from settings import FOCUS_LOST
from system.patterns.event_queue import Event
from ui.end_screen import EndScreen
from ui.hud import PlayerHUD
from ui.pause_menu import PauseMenu
from ui.settings import (
    END_SCREEN_RESULT_LABEL,
    END_SCREEN_RESULTS,
    HUD_ALIGN_RIGHT,
    NOTICE_MARGIN,
    SPECTATE_BOTTOM,
    SPECTATE_LABEL,
    UI_FONT_PATH,
    UI_FONT_SIZE,
)
from ui.widgets.canvas import UICanvas
from ui.widgets.text import shadowed_text


def build_huds(weapons: list[WeaponEntry]) -> list[PlayerHUD]:
    """Player 1 at the top left, player 2 at the top right"""
    return [
        PlayerHUD(health_color=PLAYER_COLORS[index], ammo_icon_path=entry.icon, align_right=HUD_ALIGN_RIGHT[index])
        for index, entry in enumerate(weapons)
    ]


def player_results(statuses: list[PlayerStatus]) -> list[tuple[str, tuple[int, int, int]]]:
    """How each player ended the level, in its color, nothing in single player"""
    if len(statuses) < 2:
        return []
    return [
        (END_SCREEN_RESULT_LABEL.format(number=index + 1, result=END_SCREEN_RESULTS[status.state]), PLAYER_COLORS[index])
        for index, status in enumerate(statuses)
        if status.state in END_SCREEN_RESULTS
    ]


def draw_level_ui(
    canvas: UICanvas,
    surface: pygame.Surface,
    huds: list[PlayerHUD],
    statuses: list[PlayerStatus],
    pause_menu: PauseMenu,
    end_screen: EndScreen | None,
    spectating: int | None = None,  # the other player the camera follows
    notice: tuple[str, tuple[int, int, int]] | None = None,  # text and color at the bottom left
) -> None:
    """UI coordinates stay on screen instead of passing through the camera"""
    canvas.clear()
    hud_area = None
    for hud, status in zip(huds, statuses):
        if status.state == PLAYER_GONE:
            continue
        area = hud.draw(canvas.surface, status)
        hud_area = area if hud_area is None else hud_area.union(area)
    if spectating is not None and end_screen is None:
        area = draw_spectate_label(canvas.surface, spectating)
        hud_area = area if hud_area is None else hud_area.union(area)
    pause_menu.draw(canvas.surface)
    if end_screen is not None:
        end_screen.draw(canvas.surface)
    if notice is not None:
        text, color = notice
        corner = (NOTICE_MARGIN, canvas.surface.get_height() - NOTICE_MARGIN)
        area = draw_label(canvas.surface, text, color, bottomleft=corner)
        hud_area = area if hud_area is None else hud_area.union(area)
    full_screen = pause_menu.is_open or end_screen is not None or hud_area is None
    canvas.present(surface, None if full_screen else hud_area)


_label_font: pygame.font.Font | None = None


def draw_label(surface: pygame.Surface, text: str, color: tuple[int, int, int], **anchor) -> pygame.Rect:
    """One line of text placed by a pygame.Rect anchor, like midbottom=(x, y), returns its rect"""
    global _label_font
    _label_font = _label_font or pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
    label = shadowed_text(_label_font, text, color)
    rect = label.get_rect(**anchor)
    surface.blit(label, rect)
    return rect


def draw_spectate_label(surface: pygame.Surface, index: int) -> pygame.Rect:
    """Draws the label for spectated, returns the rect of the label"""
    return draw_label(surface, SPECTATE_LABEL.format(number=index + 1), PLAYER_COLORS[index],
                      midbottom=(surface.get_width() // 2, surface.get_height() - SPECTATE_BOTTOM))


def handle_level_key(scene, event: Event, on_exit: Callable[[], None]) -> bool:
    """Menu keys shared by the host and the guest level, False when the event is for the player"""
    if event.type == FOCUS_LOST:
        scene.input_handler.release()
        scene.set_menu_open(True)
    elif event.is_press("pause") or event.is_press("menu_back"):
        scene.set_menu_open(not scene.pause_menu.is_open)
    elif scene.pause_menu.is_open and event.is_press("exit_to_menu"):
        on_exit()
    else:
        return False
    return True
