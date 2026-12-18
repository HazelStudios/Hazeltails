from collections.abc import Callable

import pygame

from constants import PLAYER_GONE
from entities.player.settings import PLAYER_COLORS
from entities.player.weapons import WeaponEntry
from scenes.level_view import PlayerStatus
from settings import FOCUS_LOST
from system.event_queue import Event
from ui.canvas import UICanvas
from ui.controls_menu import ControlsMenu
from ui.end_screen import EndScreen
from ui.hud import PlayerHUD
from ui.settings import END_SCREEN_RESULT_LABEL, END_SCREEN_RESULTS, HUD_ALIGN_RIGHT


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
) -> None:
    """UI coordinates stay on screen instead of passing through the camera"""
    canvas.clear()
    hud_area = None
    for hud, status in zip(huds, statuses):
        if status.state == PLAYER_GONE:
            continue
        area = hud.draw(canvas.surface, status)
        hud_area = area if hud_area is None else hud_area.union(area)
    controls_menu.draw(canvas.surface)
    if end_screen is not None:
        end_screen.draw(canvas.surface)
    full_screen = controls_menu.is_open or end_screen is not None or hud_area is None
    canvas.present(surface, None if full_screen else hud_area)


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
