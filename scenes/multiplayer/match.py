from collections.abc import Callable
from functools import partial

from entities.player.loadout import PLAYER_WEAPONS
from net.room_client import RoomClient
from net.room_server import RoomServer
from net.settings import GUEST_SLOT, HOST_SLOT, MAX_PLAYERS
from scenes.base import Scene
from scenes.level.level_scene import LevelScene
from scenes.level.level_view import Snapshot
from scenes.multiplayer.guest_level_scene import GuestLevelScene
from settings import NET_LOST
from system.input.input_handler import InputState
from system.patterns.event_queue import Event, EventQueue, pump_connection
from ui.settings import MENU_PAUSES_GAME, ROOM_CONNECTION_LOST
from world.level_list import LEVELS


class Match:
    """The room connection, shared by the scenes of one multiplayer game from the lobby to the end"""

    def __init__(
        self,
        client: RoomClient,
        change_scene: Callable[[Scene], None],
        on_exit: Callable[[str], None],
        server: RoomServer | None = None,  # only the host has one
    ):
        self.client = client
        self.change_scene = change_scene
        self.on_exit = on_exit
        self.server = server
        self.starting = False  # a start was asked and has not arrived yet
        self.guest_left = False  # the host goes on alone, without the server
        self.host_weapon = PLAYER_WEAPONS[0]

    def request_start(self, level: int | None = None) -> None:
        """Host only, the server answers both players with the start message"""
        if self.guest_left:
            self.open_host_level(level, [self.host_weapon])
            return
        if self.starting:
            return
        self.starting = True
        message = {"type": "start"}
        if level is not None:
            message["level"] = level
        self.client.send(message)

    def start(self, message: dict) -> bool:
        """Open the level the start message names, False when it is malformed"""
        self.starting = False
        try:
            you, level = int(message["you"]), int(message["level"])
            choices = [int(index) for index in message["players"]]
        except (KeyError, TypeError, ValueError, OverflowError):
            return False
        if not 1 <= you <= MAX_PLAYERS or not 0 <= level < len(LEVELS) or len(choices) != MAX_PLAYERS:
            return False
        if not all(0 <= index < len(PLAYER_WEAPONS) and PLAYER_WEAPONS[index].available for index in choices):
            return False
        weapons = [PLAYER_WEAPONS[index] for index in choices]
        if you == HOST_SLOT + 1:
            self.host_weapon = weapons[HOST_SLOT]
            self.open_host_level(level, weapons)
        else:
            self.change_scene(GuestLevelScene(LEVELS[level], weapons, self))
        return True

    def start_solo(self, level: int, weapon) -> None:
        """The host plays without a guest, the server is not asked"""
        self.guest_left = True
        self.host_weapon = weapon
        self.open_host_level(level, [weapon])

    def open_host_level(self, level: int, weapons: list) -> None:
        on_next = partial(self.request_start, level + 1) if level + 1 < len(LEVELS) else None
        self.change_scene(LevelScene(LEVELS[level], weapons, self.leave, on_next, partial(self.request_start, level),
                                     HostSession(self)))

    def leave(self, message: str = "") -> None:
        self.close()
        self.on_exit(message)

    def close(self) -> None:
        self.client.send({"type": "leave"})
        self.client.close()
        if self.server is not None:
            self.server.stop()


class HostSession:
    """The host's side of a level: the guest's input comes in, snapshots go out"""

    def __init__(self, match: Match):
        self.match = match
        self.guest_left = match.guest_left
        self.ready = self.guest_left  # the guest finished loading the level, or is not coming
        self.input = InputState()

    @property
    def pauses(self) -> bool:
        """Only alone, the guest would keep playing"""
        return self.guest_left and MENU_PAUSES_GAME

    def poll(self, queue: EventQueue) -> None:
        pump_connection(self.match.client, queue)

    def handle_event(self, event: Event) -> None:
        if event.type == NET_LOST:
            self.match.leave(ROOM_CONNECTION_LOST)
            return
        message = event.message
        kind = message.get("type")
        if kind == "ready":
            self.ready = True
        elif kind == "input":
            state = InputState.from_message(message)
            if state is not None:
                self.input = self.input.merged(state)
        elif kind == "room":
            players = message.get("players")
            if isinstance(players, list) and len(players) == MAX_PLAYERS and players[GUEST_SLOT] is None:
                self.guest_left = self.match.guest_left = True
                self.ready = True
        elif kind == "start":
            self.match.start(message)
        elif kind == "error":
            self.match.starting = False
        elif kind == "closed":
            self.match.leave(ROOM_CONNECTION_LOST)

    def remote_inputs(self) -> list[InputState]:
        """The guest's input for one step, its presses are used once"""
        state = self.input
        self.input = state.held_only()
        return [state]

    def send(self, build_snapshot: Callable[[], Snapshot]) -> None:
        self.match.client.send(build_snapshot().to_message())

    def close(self) -> None:
        self.match.close()
