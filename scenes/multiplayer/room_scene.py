from collections.abc import Callable

import pygame

from constants import SOUND_MENU_MOVE, SOUND_MENU_SELECT
from entities.player.loadout import PLAYER_WEAPONS, Loadout
from net.room_client import RoomClient
from net.room_server import RoomServer
from net.room_state import RoomState
from scenes.base import Scene
from scenes.multiplayer.match import Match
from settings import NET_LOST, NET_MESSAGE, WINDOW_SIZE
from system.patterns.event_queue import Event, EventQueue, pump_connection
from ui.player_card import draw_card_weapon, draw_player_card
from ui.settings import (
    MENU_BACKGROUND_PATH,
    ROOM_BACK_LABEL,
    ROOM_CARD_GAP,
    ROOM_CARD_ICON_SCALE,
    ROOM_CARD_SIZE,
    ROOM_CARD_TOP,
    ROOM_CODE_FONT_SIZE,
    ROOM_CODE_TOP,
    ROOM_CONNECTION_LOST,
    ROOM_HOST_LEFT,
    ROOM_LEVEL_LABEL,
    ROOM_LEVEL_TOP,
    ROOM_MARGIN,
    ROOM_PLAYER_LABEL,
    ROOM_START_LABEL,
    ROOM_START_TOP,
    ROOM_UNKNOWN_NAME,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_SCALE,
    UI_TEXT_COLOR,
)
from ui.widgets.assets import load_image
from ui.widgets.canvas import UICanvas
from ui.widgets.menu import Menu, MenuItem
from ui.widgets.text import shadowed_text
from world.level_list import LEVELS

BACK, WEAPON, LEVEL, START = range(4)


class RoomScene(Scene):
    """The lobby, showing the latest snapshot the server sent"""

    def __init__(
        self,
        client: RoomClient,
        code: str,
        loadout: Loadout,
        on_exit: Callable[[str], None],
        change_scene: Callable[[Scene], None],
        server: RoomServer | None = None,  # only the host has one
    ):
        super().__init__()
        self.client = client
        self.loadout = loadout
        self.match = Match(client, change_scene, on_exit, server)
        self.state: RoomState | None = None
        self.requested_level = 0
        self.menu = Menu(ROOM_BACK_LABEL, [
            MenuItem(ROOM_BACK_LABEL, self.leave),
            MenuItem("", enabled=False),
            MenuItem("", enabled=False),
            MenuItem(ROOM_START_LABEL, self.start, enabled=False),
        ])
        self.canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.background = pygame.transform.scale_by(load_image(MENU_BACKGROUND_PATH), UI_SCALE).convert()
        self.font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        code_font = pygame.font.Font(UI_FONT_PATH, ROOM_CODE_FONT_SIZE)
        self.code = shadowed_text(code_font, code, UI_TEXT_COLOR)
        self.icons = [
            None if entry.icon is None else pygame.transform.scale_by(load_image(entry.icon), ROOM_CARD_ICON_SCALE)
            for entry in PLAYER_WEAPONS
        ]

    def poll(self, queue: EventQueue) -> None:
        pump_connection(self.client, queue)

    def handle_event(self, event: Event):
        if event.type == NET_LOST:
            self.leave(ROOM_CONNECTION_LOST)
        elif event.type == NET_MESSAGE:
            self.receive(event.message)
        elif event.is_press("menu_up"):
            self.sounds.append(SOUND_MENU_MOVE)
            self.menu.move(-1)
        elif event.is_press("menu_down"):
            self.sounds.append(SOUND_MENU_MOVE)
            self.menu.move(1)
        elif event.is_press("menu_left"):
            self.change_choice(-1)
        elif event.is_press("menu_right"):
            self.change_choice(1)
        elif event.is_press("menu_select"):
            self.sounds.append(SOUND_MENU_SELECT)
            self.menu.activate()
        elif event.is_press("menu_back"):
            self.sounds.append(SOUND_MENU_SELECT)
            self.leave()

    def start(self) -> None:
        if None in self.state.players:
            self.match.start_solo(self.requested_level, PLAYER_WEAPONS[self.loadout.index])
        else:
            self.match.request_start()

    def change_choice(self, direction: int) -> None:
        if self.state is None:
            return
        if self.menu.index == WEAPON:
            self.sounds.append(SOUND_MENU_MOVE)
            self.loadout.cycle(direction)
            self.client.send({"type": "set_weapon", "index": self.loadout.index})
        elif self.menu.index == LEVEL and self.state.is_host:
            self.sounds.append(SOUND_MENU_MOVE)
            # Kept apart from the snapshot so quick presses add up
            self.requested_level = (self.requested_level + direction) % len(LEVELS)
            self.client.send({"type": "set_level", "index": self.requested_level})

    def update(self, dt):
        pass

    def receive(self, message: dict) -> None:
        kind = message.get("type")
        if kind == "closed":
            self.leave(ROOM_HOST_LEFT)
        elif kind == "room":
            state = RoomState.from_message(message)
            if state is not None:
                self.show(state)
        elif kind == "start":
            self.match.start(message)
        elif kind == "error":
            self.match.starting = False

    def show(self, state: RoomState) -> None:
        first = self.state is None
        if first:
            self.requested_level = state.level
        self.state = state
        weapon, level = self.menu.items[WEAPON], self.menu.items[LEVEL]
        weapon.enabled = True
        name = LEVELS[state.level].name if 0 <= state.level < len(LEVELS) else ROOM_UNKNOWN_NAME
        level.label = ROOM_LEVEL_LABEL.format(name=name)
        level.enabled = state.is_host
        self.menu.items[START].enabled = state.is_host
        if first:
            self.menu.index = WEAPON

    def leave(self, message: str = "") -> None:
        self.match.leave(message)

    def close(self) -> None:
        self.match.close()

    def render(self, surface):
        surface.blit(self.background, (0, 0))
        self.canvas.clear()
        canvas = self.canvas.surface
        center_x = canvas.get_width() // 2
        self.menu.draw_item(canvas, BACK, topleft=(ROOM_MARGIN + self.menu.marker_width, ROOM_MARGIN))
        canvas.blit(self.code, self.code.get_rect(midtop=(center_x, ROOM_CODE_TOP)))
        if self.state is not None:
            self.draw_room(canvas, center_x)
        self.canvas.present(surface)

    def draw_room(self, canvas: pygame.Surface, center_x: int) -> None:
        width, height = ROOM_CARD_SIZE
        left = center_x - width - ROOM_CARD_GAP // 2
        for slot, weapon in enumerate(self.state.players):
            card = pygame.Rect(left + slot * (width + ROOM_CARD_GAP), ROOM_CARD_TOP, width, height)
            local = slot == self.state.you - 1
            title = ROOM_PLAYER_LABEL.format(number=slot + 1)
            draw_player_card(canvas, card, self.font, title, local, weapon is not None)
            if weapon is None:
                continue
            icon = self.icons[weapon] if 0 <= weapon < len(self.icons) else None
            draw_card_weapon(canvas, card, self.font, icon, local and self.menu.index == WEAPON)
        self.menu.draw_item(canvas, LEVEL, midtop=(center_x, ROOM_LEVEL_TOP))
        self.menu.draw_item(canvas, START, midtop=(center_x, ROOM_START_TOP))
