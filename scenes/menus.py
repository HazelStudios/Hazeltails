from collections.abc import Callable
from functools import partial

from entities.player.weapons import PLAYER_WEAPONS, WeaponEntry
from scenes.base import Scene
from scenes.level_scene import LevelScene
from scenes.menu_scene import MenuScene
from ui.menu import Menu, MenuItem
from world.levels import LEVELS, LevelEntry

ChangeScene = Callable[[Scene], None]


def main_menu(change_scene: ChangeScene, quit_game: Callable[[], None]) -> MenuScene:
    scene: MenuScene

    def home():
        change_scene(scene)

    menu = Menu("Main menu", [
        MenuItem("Start Game", lambda: change_scene(level_select(change_scene, home))),
        MenuItem("Multiplayer", enabled=False),
        MenuItem("Settings", enabled=False),
        MenuItem("Quit", quit_game),
    ])
    scene = MenuScene(menu, quit_game, show_game_title=True)
    return scene


def level_select(change_scene: ChangeScene, home: Callable[[], None]) -> MenuScene:
    scene: MenuScene

    def back():
        change_scene(scene)

    def choose(level: LevelEntry):
        change_scene(weapon_select(change_scene, level, back, home))

    menu = Menu("Select level", [MenuItem(level.name, partial(choose, level)) for level in LEVELS])
    scene = MenuScene(menu, home)
    return scene


def weapon_select(change_scene: ChangeScene, level: LevelEntry, back: Callable[[], None], home: Callable[[], None]) -> MenuScene:
    def choose(weapon: WeaponEntry):
        change_scene(LevelScene(level.path, weapon, home))

    menu = Menu("Select weapon", [
        MenuItem(weapon.name, partial(choose, weapon), weapon.available) for weapon in PLAYER_WEAPONS
    ])
    return MenuScene(menu, back)
