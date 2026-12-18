from pathlib import Path

from constants import END_WIN, PLAYER_ACTIVE, PLAYER_FINISHED
from entities.player.loadout import WeaponEntry
from entities.player.settings import PLAYER_SIZE
from net.settings import GUEST_SLOT, SILENCE_NOTICE
from scenes.base import Scene
from scenes.level.entity_factory import load_npc_flyweights, projectile_flyweights, standing_at
from scenes.level.level_renderer import LevelRenderer
from scenes.level.level_ui import build_huds, draw_level_ui, handle_level_key, player_results
from scenes.level.level_view import Snapshot
from scenes.level.player_roster import Spectator
from settings import KEY_UP, NET_LOST, NET_MESSAGE, WINDOW_SIZE
from system.graphics.camera import Camera
from system.input.input_handler import InputHandler, InputState
from system.patterns.event_queue import Event, EventQueue, pump_connection
from system.physics.geometry import Rect
from system.settings import GAME_OVER_MUSIC, WIN_MUSIC
from ui.end_screen import EndScreen
from ui.pause_menu import PauseMenu
from ui.settings import (
    GAME_OVER_TITLE,
    GAME_OVER_TITLE_COLOR,
    GUEST_WAITING_LABEL,
    HOST_LOST_COLOR,
    HOST_LOST_LABEL,
    ROOM_CONNECTION_LOST,
    ROOM_HOST_LEFT,
    UI_SCALE,
    WIN_TITLE,
    WIN_TITLE_COLOR,
)
from ui.widgets.canvas import UICanvas
from ui.widgets.menu import MenuItem
from world.level import Level
from world.level_list import LevelEntry


class GuestLevelScene(Scene):
    """The guest's side of a level: sends its input and draws the host's snapshots with its own camera"""

    local_index = GUEST_SLOT

    def __init__(self, entry: LevelEntry, weapons: list[WeaponEntry], match):
        super().__init__()
        self.match = match
        self.level = Level(entry.path)
        self.level_music = entry.music
        npc_flyweights = load_npc_flyweights()
        self.camera = Camera(WINDOW_SIZE, self.level.bounds)
        self.renderer = LevelRenderer(self.camera, npc_flyweights, projectile_flyweights(npc_flyweights))
        self.renderer.load_world(self.level, entry)
        self.renderer.load_sprites({spawn.kind for spawn in self.level.npc_spawns})
        self.input_handler = InputHandler()
        self.ui_canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.huds = build_huds(weapons)
        self.pause_menu = PauseMenu()
        waiting = MenuItem(GUEST_WAITING_LABEL, enabled=False)
        self.game_over = EndScreen(GAME_OVER_TITLE, GAME_OVER_TITLE_COLOR, waiting, match.leave, self.sounds.append)
        self.win = EndScreen(WIN_TITLE, WIN_TITLE_COLOR, waiting, match.leave, self.sounds.append)
        self.end_screen: EndScreen | None = None
        self.snapshot: Snapshot | None = None
        self.sent = InputState()  # held keys the host last heard of
        self.spectator = Spectator(self.local_index)
        spawn = Rect(*standing_at(self.level.spawn, PLAYER_SIZE), *PLAYER_SIZE)
        self.camera.follow(spawn)
        match.client.send({"type": "ready"})

    @property
    def music(self) -> Path | None:
        """Same choice as the host's, from the players' states"""
        states = [] if self.snapshot is None else [status.state for status in self.snapshot.statuses]
        if self.snapshot is None or PLAYER_ACTIVE in states:
            return self.level_music
        if PLAYER_FINISHED in states:
            return WIN_MUSIC
        return GAME_OVER_MUSIC if self.end_screen is not None else None

    def poll(self, queue: EventQueue) -> None:
        pump_connection(self.match.client, queue)

    def set_menu_open(self, is_open: bool) -> None:
        self.pause_menu.is_open = is_open
        self.input_handler.clear()

    def handle_event(self, event: Event) -> None:
        if event.type == NET_LOST:
            self.match.leave(ROOM_CONNECTION_LOST)
        elif event.type == NET_MESSAGE:
            self.receive(event.message)
        elif event.type == KEY_UP:
            self.input_handler.handle_event(event)
        elif self.end_screen is not None:
            self.end_screen.handle_event(event)
        elif not handle_level_key(self, event, self.match.leave):
            self.input_handler.handle_event(event)

    def receive(self, message: dict) -> None:
        kind = message.get("type")
        if kind == "snapshot":
            snapshot = Snapshot.from_message(message)
            if snapshot is not None and len(snapshot.statuses) == len(self.huds):
                self.apply(snapshot)
        elif kind == "start":
            self.match.start(message)
        elif kind == "closed":
            self.match.leave(ROOM_HOST_LEFT)

    def apply(self, snapshot: Snapshot) -> None:
        self.snapshot = snapshot
        for name, x, y in snapshot.sounds:
            if self.camera.sees(Rect(x, y, 1, 1)):
                self.sounds.append(name)
        if snapshot.end is not None and self.end_screen is None:
            self.set_menu_open(False)
            won = snapshot.end == END_WIN
            self.end_screen = self.win if won else self.game_over
            self.end_screen.open(player_results(snapshot.statuses) if won else ())

    def follow(self, dt: float) -> None:
        if self.snapshot is None:
            return
        index = self.spectator.update(dt, [status.state for status in self.snapshot.statuses])
        view = self.snapshot.players[index]
        if view is None:
            return
        rect = Rect(0, 0, *PLAYER_SIZE)
        rect.set_midbottom(*view.feet)
        self.camera.follow(rect)

    def update(self, dt) -> None:
        self.follow(dt)
        if self.end_screen is not None:
            return
        state = InputState() if self.pause_menu.is_open else self.input_handler.sample()
        if state != self.sent:
            self.match.client.send(state.to_message())
            self.sent = state.held_only()

    def render(self, surface) -> None:
        self.renderer.draw_world(surface)
        snapshot = self.snapshot
        if snapshot is None or snapshot.barriers_closed:
            self.renderer.draw_barriers(surface, self.level.barriers)
        statuses = []
        if snapshot is not None:
            for view in snapshot.npcs:
                self.renderer.draw_actor(surface, view)
            for view in snapshot.projectiles:
                self.renderer.draw_projectile(surface, view)
            for view in snapshot.players:
                if view is not None:
                    self.renderer.draw_actor(surface, view)
            statuses = snapshot.statuses
        draw_level_ui(self.ui_canvas, surface, self.huds, statuses, self.pause_menu, self.end_screen,
                      self.spectator.spectating, self.notice())

    def notice(self):
        if self.match.client.silent_for < SILENCE_NOTICE:
            return None
        return HOST_LOST_LABEL, HOST_LOST_COLOR

    def close(self) -> None:
        self.match.close()
