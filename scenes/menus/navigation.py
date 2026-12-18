from collections.abc import Callable
from functools import partial

from entities.player.loadout import Loadout
from net import room_code
from net.room_client import RoomClient
from net.room_server import RoomServer
from net.settings import BIND_HOST, HOST_IP_VARIABLE, LOOPBACK_ADDRESS, ROOM_PORT
from scenes.base import Scene
from scenes.level.level_scene import LevelScene
from scenes.menus.menu_scene import MenuScene
from scenes.menus.settings_scene import SettingsScene
from scenes.multiplayer.join_scene import JoinScene
from scenes.multiplayer.room_scene import RoomScene
from system.preferences import Preferences
from ui.settings import ROOM_HOST_ADDRESS_ERROR, ROOM_HOSTING_ERROR
from ui.widgets.menu import Menu, MenuItem
from world.level_list import LEVELS

ChangeScene = Callable[[Scene], None]


def main_menu(change_scene: ChangeScene, quit_game: Callable[[], None], preferences: Preferences) -> MenuScene:
    scene: MenuScene
    loadout = Loadout()

    def home():
        change_scene(scene)

    menu = Menu("Main menu", [
        MenuItem("Start Game", lambda: change_scene(level_select(change_scene, home, loadout))),
        MenuItem("Multiplayer", lambda: change_scene(multiplayer_menu(change_scene, home, loadout))),
        MenuItem("Settings", lambda: change_scene(SettingsScene(preferences, home, loadout))),
        MenuItem("Quit", quit_game),
    ])
    scene = MenuScene(menu, None, loadout, show_game_title=True)
    return scene


def level_select(change_scene: ChangeScene, home: Callable[[], None], loadout: Loadout) -> MenuScene:
    def choose(index: int):
        on_next = partial(choose, index + 1) if index + 1 < len(LEVELS) else None
        change_scene(LevelScene(LEVELS[index], [loadout.weapon], home, on_next))

    menu = Menu("Select level", [MenuItem(level.name, partial(choose, index)) for index, level in enumerate(LEVELS)])
    return MenuScene(menu, home, loadout)


def multiplayer_menu(change_scene: ChangeScene, home: Callable[[], None], loadout: Loadout) -> MenuScene:
    scene: MenuScene

    def back(message: str = ""):
        scene.message = message
        change_scene(scene)

    def create():
        try:
            change_scene(host_room(loadout, back, change_scene))
        except ValueError:
            back(ROOM_HOST_ADDRESS_ERROR.format(variable=HOST_IP_VARIABLE))
        except OSError:
            back(ROOM_HOSTING_ERROR.format(port=ROOM_PORT))

    menu = Menu("Multiplayer", [
        MenuItem("Create room", create),
        MenuItem("Join room", lambda: change_scene(JoinScene(loadout, change_scene, back))),
    ])
    scene = MenuScene(menu, home, loadout)
    return scene


def host_room(loadout: Loadout, on_exit: Callable[[str], None], change_scene: ChangeScene) -> RoomScene:
    """Start the server on this computer and enter its room"""
    code = room_code.encode(room_code.local_address(), ROOM_PORT)
    server = RoomServer(BIND_HOST, ROOM_PORT)
    server.start()
    client = RoomClient()
    try:
        client.connect(LOOPBACK_ADDRESS, ROOM_PORT)
    except OSError:
        server.stop()
        raise
    client.send({"type": "create", "weapon": loadout.index})
    return RoomScene(client, code, loadout, on_exit, change_scene, server)
