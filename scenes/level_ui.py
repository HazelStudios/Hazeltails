from collections.abc import Callable

import pygame

from constants import PLAYER_GONE
from entities.player.settings import PLAYER_COLORS
from ui.text import shadowed_text
from entities.player.weapons import WeaponEntry
from scenes.level_view import PlayerStatus
from settings import FOCUS_LOST
from system.event_queue import Event
from ui.canvas import UICanvas
from ui.controls_menu import ControlsMenu
from ui.end_screen import EndScreen
from ui.hud import PlayerHUD
from ui.settings import (
    END_SCREEN_RESULT_LABEL,
    END_SCREEN_RESULTS,
    HUD_ALIGN_RIGHT,
    SPECTATE_BOTTOM,
    SPECTATE_LABEL,
    UI_FONT_PATH,
    UI_FONT_SIZE,
)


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
    controls_menu: ControlsMenu,
    end_screen: EndScreen | None,
    spectating: int | None = None,  # the other player the camera follows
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
    controls_menu.draw(canvas.surface)
    if end_screen is not None:
        end_screen.draw(canvas.surface)
    full_screen = controls_menu.is_open or end_screen is not None or hud_area is None
    canvas.present(surface, None if full_screen else hud_area)


_spectate_font: pygame.font.Font | None = None


def draw_spectate_label(surface: pygame.Surface, index: int) -> pygame.Rect:
    """Draws the label for spectated, returns the rect of the label"""
    global _spectate_font
    _spectate_font = _spectate_font or pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
    label = shadowed_text(_spectate_font, SPECTATE_LABEL.format(number=index + 1), PLAYER_COLORS[index])
    rect = label.get_rect(midbottom=(surface.get_width() // 2, surface.get_height() - SPECTATE_BOTTOM))
    surface.blit(label, rect)
    return rect


def handle_level_key(scene, event: Event, on_exit: Callable[[], None]) -> bool:
    """Menu keys shared by the host and the guest level, False when the event is for the player"""
    if event.type == FOCUS_LOST:
        scene.input_handler.release()
        scene.set_menu_open(True)
    elif event.is_press("pause") or event.is_press("menu_back"):
        scene.set_menu_open(not scene.controls_menu.is_open)
    elif scene.controls_menu.is_open and event.is_press("exit_to_menu"):
        on_exit()
    else:
        return False
    return True
