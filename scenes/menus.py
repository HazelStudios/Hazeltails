from collections.abc import Callable
from functools import partial

from entities.player.weapons import Loadout
from scenes.base import Scene
from scenes.level_scene import LevelScene
from scenes.menu_scene import MenuScene
from ui.menu import Menu, MenuItem
from world.levels import LEVELS, LevelEntry

ChangeScene = Callable[[Scene], None]


def main_menu(change_scene: ChangeScene, quit_game: Callable[[], None]) -> MenuScene:
    scene: MenuScene
    loadout = Loadout()

    def home():
        change_scene(scene)

    menu = Menu("Main menu", [
        MenuItem("Start Game", lambda: change_scene(level_select(change_scene, home, loadout))),
        MenuItem("Multiplayer", enabled=False),
        MenuItem("Settings", enabled=False),
        MenuItem("Quit", quit_game),
    ])
    scene = MenuScene(menu, quit_game, loadout, show_game_title=True)
    return scene


def level_select(change_scene: ChangeScene, home: Callable[[], None], loadout: Loadout) -> MenuScene:
    def choose(level: LevelEntry):
        change_scene(LevelScene(level.path, loadout.weapon, home))

    menu = Menu("Select level", [MenuItem(level.name, partial(choose, level)) for level in LEVELS])
    return MenuScene(menu, home, loadout)

