from collections.abc import Callable

import pygame

from entities.player.weapons import PLAYER_WEAPONS, Loadout
from net.room_client import RoomClient
from net.room_server import RoomServer
from net.room_state import RoomState
from scenes.base import Scene
from settings import KEY_BINDINGS, WINDOW_SIZE
from ui.assets import load_image
from ui.canvas import UICanvas
from ui.menu import Menu, MenuItem
from ui.player_card import draw_card_weapon, draw_player_card
from ui.settings import (
    MENU_BACKGROUND_PATH,
    ROOM_BACK_LABEL,
    ROOM_CARD_GAP,
    ROOM_CARD_ICON_SCALE,
    ROOM_CARD_SIZE,
    ROOM_CARD_TOP,
    ROOM_CARD_WEAPON_TOP,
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
from ui.text import shadowed_text
from world.levels import LEVELS

BACK, WEAPON, LEVEL, START = range(4)


class RoomScene(Scene):
    """The lobby, showing the latest snapshot the server sent"""

    def __init__(
        self,
        client: RoomClient,
        code: str,
        loadout: Loadout,
        on_exit: Callable[[str], None],
        server: RoomServer | None = None,  # only the host has one
    ):
        self.client = client
        self.loadout = loadout
        self.on_exit = on_exit
        self.server = server
        self.state: RoomState | None = None
        self.requested_level = 0
        self.menu = Menu(ROOM_BACK_LABEL, [
            MenuItem(ROOM_BACK_LABEL, self.leave),
            MenuItem("", enabled=False),
            MenuItem("", enabled=False),
            MenuItem(ROOM_START_LABEL, enabled=False),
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

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in KEY_BINDINGS["menu_up"]:
            self.menu.move(-1)
        elif event.key in KEY_BINDINGS["menu_down"]:
            self.menu.move(1)
        elif event.key in KEY_BINDINGS["menu_left"]:
            self.change_choice(-1)
        elif event.key in KEY_BINDINGS["menu_right"]:
            self.change_choice(1)
        elif event.key in KEY_BINDINGS["menu_select"]:
            self.menu.activate()
        elif event.key in KEY_BINDINGS["menu_back"]:
            self.leave()

    def change_choice(self, direction: int) -> None:
        if self.state is None:
            return
        if self.menu.index == WEAPON:
            self.loadout.cycle(direction)
            self.client.send({"type": "set_weapon", "index": self.loadout.index})
        elif self.menu.index == LEVEL and self.state.is_host:
            # Kept apart from the snapshot so quick presses add up
            self.requested_level = (self.requested_level + direction) % len(LEVELS)
            self.client.send({"type": "set_level", "index": self.requested_level})

    def update(self, dt):
        self.apply(self.client.poll())

    def apply(self, messages: list[dict]) -> None:
        for message in messages:
            if message.get("type") == "closed":
                self.leave(ROOM_HOST_LEFT)
                return
            if message.get("type") == "room":
                state = RoomState.from_message(message)
                if state is not None:
                    self.show(state)
        if not self.client.connected:
            self.leave(ROOM_CONNECTION_LOST)

    def show(self, state: RoomState) -> None:
        first = self.state is None
        if first:
            self.requested_level = state.level
        self.state = state
        weapon, level = self.menu.items[WEAPON], self.menu.items[LEVEL]
        weapon.label = self.weapon_name(state.my_weapon)
        weapon.enabled = True
        name = LEVELS[state.level].name if 0 <= state.level < len(LEVELS) else ROOM_UNKNOWN_NAME
        level.label = ROOM_LEVEL_LABEL.format(name=name)
        level.enabled = state.is_host
        if first:
            self.menu.index = WEAPON

    def weapon_name(self, index: int) -> str:
        return PLAYER_WEAPONS[index].name if 0 <= index < len(PLAYER_WEAPONS) else ROOM_UNKNOWN_NAME

    def leave(self, message: str = "") -> None:
        self.close()
        self.on_exit(message)

    def close(self) -> None:
        self.client.send({"type": "leave"})
        self.client.close()
        if self.server is not None:
            self.server.stop()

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
            name_position = (card.centerx, card.top + ROOM_CARD_WEAPON_TOP)
            if local:
                self.menu.draw_item(canvas, WEAPON, midtop=name_position)
            else:
                name = shadowed_text(self.font, self.weapon_name(weapon), UI_TEXT_COLOR)
                canvas.blit(name, name.get_rect(midtop=name_position))
            draw_card_weapon(canvas, card, self.icons[weapon] if 0 <= weapon < len(self.icons) else None)
        self.menu.draw_item(canvas, LEVEL, midtop=(center_x, ROOM_LEVEL_TOP))
        self.menu.draw_item(canvas, START, midtop=(center_x, ROOM_START_TOP))
