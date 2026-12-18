from collections.abc import Callable

import pygame

from constants import SOUND_MENU_SELECT
from entities.player.loadout import Loadout
from net import room_code
from net.room_client import RoomClient
from net.settings import CONNECT_TIMEOUT, ROOM_CODE_ALPHABET, ROOM_CODE_GROUP, ROOM_CODE_LENGTH, ROOM_CODE_SEPARATOR
from scenes.base import Scene
from scenes.multiplayer.room_scene import RoomScene
from settings import KEY_DOWN, NET_LOST, NET_MESSAGE, WINDOW_SIZE
from system.patterns.event_queue import Event, EventQueue, pump_connection
from ui.settings import (
    JOIN_ERROR_TOP,
    JOIN_FIELD_TOP,
    JOIN_HINT,
    JOIN_HINT_TOP,
    JOIN_TITLE,
    JOIN_TITLE_TOP,
    JOIN_WAITING_TEXT,
    MENU_BACKGROUND_PATH,
    MENU_MESSAGE_COLOR,
    ROOM_FULL,
    ROOM_INVALID_CODE,
    ROOM_UNREACHABLE,
    SCREEN_TITLE_FONT_SIZE,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_SCALE,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
)
from ui.widgets.assets import load_image
from ui.widgets.canvas import UICanvas
from ui.widgets.text import shadowed_text
from ui.widgets.text_input import TextInput


class JoinScene(Scene):
    """Type a room code, then wait for the room to accept"""

    def __init__(
        self,
        loadout: Loadout,
        change_scene: Callable[[Scene], None],
        on_exit: Callable[..., None],
    ):
        super().__init__()
        self.loadout = loadout
        self.change_scene = change_scene
        self.on_exit = on_exit
        self.field = TextInput(ROOM_CODE_ALPHABET, ROOM_CODE_LENGTH, ROOM_CODE_GROUP, ROOM_CODE_SEPARATOR)
        self.client = RoomClient()
        self.waiting: float | None = None  # seconds since the join was sent, None while typing
        self.target: tuple[str, int] | None = None  # address to connect to, once the waiting text is on screen
        self.shown = False
        self.error = ""
        self.canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.background = pygame.transform.scale_by(load_image(MENU_BACKGROUND_PATH), UI_SCALE).convert()
        title_font = pygame.font.Font(UI_FONT_PATH, SCREEN_TITLE_FONT_SIZE)
        self.font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        self.title = shadowed_text(title_font, JOIN_TITLE, UI_TITLE_COLOR)
        self.hint = shadowed_text(self.font, JOIN_HINT, UI_TEXT_COLOR)

    def poll(self, queue: EventQueue) -> None:
        if self.waiting is not None and self.target is None:
            pump_connection(self.client, queue)

    def handle_event(self, event: Event):
        if event.type in (NET_MESSAGE, NET_LOST):
            if self.waiting is not None:
                self.receive(event)
        elif event.is_press("menu_back"):
            self.sounds.append(SOUND_MENU_SELECT)
            self.close()
            self.on_exit()
        elif self.waiting is not None or event.type != KEY_DOWN:
            return
        elif event.is_press("text_submit"):
            self.sounds.append(SOUND_MENU_SELECT)
            self.join()
        else:
            self.error = ""
            self.field.handle_event(event)

    def receive(self, event: Event) -> None:
        if event.type == NET_LOST:
            self.fail(ROOM_UNREACHABLE)
            return
        kind = event.message.get("type")
        if kind == "room":
            room = RoomScene(self.client, self.field.display_text, self.loadout, self.on_exit, self.change_scene)
            self.waiting = None
            self.client = RoomClient()  # the room owns the connection now
            self.change_scene(room)
            room.handle_event(event)
        elif kind == "error":
            self.fail(ROOM_FULL if event.message.get("reason") == "full" else ROOM_UNREACHABLE)
        elif kind == "closed":
            self.fail(ROOM_UNREACHABLE)

    def join(self) -> None:
        try:
            self.target = room_code.decode(self.field.text)
        except ValueError:
            self.error = ROOM_INVALID_CODE
            return
        self.error = ""
        self.waiting = 0.0
        self.shown = False

    def connect(self) -> None:
        ip, port = self.target
        self.target = None
        try:
            self.client.connect(ip, port)
        except OSError:
            self.fail(ROOM_UNREACHABLE)
            return
        self.client.send({"type": "join", "weapon": self.loadout.index})

    def update(self, dt):
        self.field.update(dt)
        if self.waiting is None:
            return
        if self.target is not None:
            if self.shown:  # connecting blocks, so the waiting text is drawn first
                self.connect()
            return
        self.waiting += dt
        if self.waiting >= CONNECT_TIMEOUT:
            self.fail(ROOM_UNREACHABLE)

    def fail(self, error: str) -> None:
        self.close()
        self.error = error

    def close(self) -> None:
        self.client.close()
        self.waiting = None
        self.target = None

    def render(self, surface):
        surface.blit(self.background, (0, 0))
        self.canvas.clear()
        canvas = self.canvas.surface
        center_x = canvas.get_width() // 2
        canvas.blit(self.title, self.title.get_rect(midtop=(center_x, JOIN_TITLE_TOP)))
        canvas.blit(self.hint, self.hint.get_rect(midtop=(center_x, JOIN_HINT_TOP)))
        self.field.draw(canvas, center_x, JOIN_FIELD_TOP)
        if self.waiting is not None:
            waiting = shadowed_text(self.font, JOIN_WAITING_TEXT, UI_TEXT_COLOR)
            canvas.blit(waiting, waiting.get_rect(midtop=(center_x, JOIN_ERROR_TOP)))
        elif self.error:
            error = shadowed_text(self.font, self.error, MENU_MESSAGE_COLOR)
            canvas.blit(error, error.get_rect(midtop=(center_x, JOIN_ERROR_TOP)))
        self.canvas.present(surface)
        self.shown = True
