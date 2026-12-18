from collections.abc import Callable
from pathlib import Path

from constants import TEAM_PLAYER
from entities.player.settings import PLAYER_FALL_DAMAGE, PLAYER_GAME_OVER_DELAY, PLAYER_SIZE, PLAYER_WIN_DELAY
from entities.player.weapons import WeaponEntry
from entities.projectile.manager import ProjectileManager
from entities.projectile.settings import PROJECTILE_POOL_SIZE
from scenes.base import Scene
from scenes.entity_factory import EntityFactory, standing_at
from scenes.level_renderer import LevelRenderer
from settings import FOCUS_LOST, KEY_BINDINGS, WINDOW_SIZE
from system.camera import Camera
from system.input_handler import InputHandler
from system.settings import COLLISION_CELL_SIZE, GAME_OVER_MUSIC, WIN_MUSIC
from system.spatial_grid import SpatialGrid
from ui.canvas import UICanvas
from ui.controls_menu import ControlsMenu
from ui.end_screen import EndScreen
from ui.hud import PlayerHUD
from ui.menu import MenuItem
from ui.settings import (
    GAME_OVER_RETRY_LABEL,
    GAME_OVER_TITLE,
    GAME_OVER_TITLE_COLOR,
    MENU_PAUSES_GAME,
    UI_SCALE,
    WIN_NEXT_LABEL,
    WIN_TITLE,
    WIN_TITLE_COLOR,
)
from world.level import Level
from world.levels import LevelEntry


class LevelScene(Scene):
    def __init__(
        self,
        entry: LevelEntry,
        weapon: WeaponEntry,
        on_exit: Callable[[], None],
        on_next: Callable[[], None] | None,  # None: this is the last level
    ):
        super().__init__()
        self.level = Level(entry.path)
        self.level_music = entry.music
        self.on_exit = on_exit
        self.projectile_manager = ProjectileManager(PROJECTILE_POOL_SIZE, COLLISION_CELL_SIZE)
        self.entity_factory = EntityFactory(
            self.level.fixed_colliders, self.level.barriers, self.projectile_manager, weapon, self.sounds.append
        )
        self.melee_targets = SpatialGrid(COLLISION_CELL_SIZE)
        self.npc_targets = SpatialGrid(COLLISION_CELL_SIZE)  # only the player, no friendly fire
        self.camera = Camera(WINDOW_SIZE, self.level.bounds)
        self.renderer = LevelRenderer(self.camera)
        self.input_handler = InputHandler()
        self.ui_canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.hud = PlayerHUD(ammo_icon_path=weapon.icon)
        self.controls_menu = ControlsMenu()
        retry = MenuItem(GAME_OVER_RETRY_LABEL, self.reset)
        next_level = MenuItem(WIN_NEXT_LABEL, on_next, enabled=on_next is not None)
        self.game_over = EndScreen(GAME_OVER_TITLE, GAME_OVER_TITLE_COLOR, retry, on_exit, self.sounds.append)
        self.win = EndScreen(WIN_TITLE, WIN_TITLE_COLOR, next_level, on_exit, self.sounds.append)
        self.show_vision = False
        self.paused = False
        self.reset()
        self.renderer.load_world(self.level, entry)
        self.renderer.load_sprites(self.player, self.npcs)

    def reset(self):
        self.level.set_barriers(closed=True)
        self.projectile_manager.clear()
        self.projectile_manager.set_obstacles(self.level.ground)
        self.player = self.entity_factory.build_player(self.level.spawn, self.melee_targets)
        self.npcs = [
            self.entity_factory.build_npc(spawn, self.player, self.npc_targets)
            for spawn in self.level.npc_spawns
        ]
        self.guards = [npc for npc, spawn in zip(self.npcs, self.level.npc_spawns) if spawn.guard]
        self.input_handler.clear()
        self.death_timer = 0.0
        self.won = False
        self.win_timer = 0.0
        self.end_screen: EndScreen | None = None  # the one that is open
        self.camera.follow(self.player.rect)

    @property
    def music(self) -> Path | None:
        if self.won:
            return WIN_MUSIC
        if not self.player.is_alive:
            return GAME_OVER_MUSIC if self.end_screen is not None else None
        return self.level_music

    def set_menu_open(self, is_open):
        self.controls_menu.is_open = is_open
        self.paused = is_open and MENU_PAUSES_GAME
        self.input_handler.clear()

    def show_end_screen(self, screen: EndScreen):
        self.set_menu_open(False)
        screen.open()
        self.end_screen = screen

    def handle_event(self, event):
        if self.end_screen is not None:
            self.end_screen.handle_event(event)
        elif event == FOCUS_LOST:
            self.set_menu_open(True)
        elif event in KEY_BINDINGS["pause"] or event in KEY_BINDINGS["menu_back"]:
            self.set_menu_open(not self.controls_menu.is_open)
        elif self.controls_menu.is_open and event in KEY_BINDINGS["exit_to_menu"]:
            self.on_exit()
        elif event in KEY_BINDINGS["toggle_vision"]:
            self.show_vision = not self.show_vision
        elif not self.paused:
            self.input_handler.handle_event(event)

    def hittables(self) -> list:
        """Entities that attacks can currently hit"""
        return [entity for entity in [self.player, *self.npcs] if entity.is_alive]

    def update(self, dt):
        if self.paused or self.end_screen is not None:
            return
        if self.won:
            self.update_win(dt)
            return
        # Melee swings happen inside player.update, so the grid must be ready before it
        self.melee_targets.clear()
        for target in self.hittables():
            self.melee_targets.insert(target, target.rect)
        for command in self.input_handler.get_commands():
            command.execute(self.player)
        self.player.update(dt, self.level.collider_grid)
        self.npc_targets.clear()
        if self.player.is_alive:
            self.npc_targets.insert(self.player, self.player.rect)
        for npc in self.npcs:
            npc.update(dt, self.level.collider_grid)
        self.npcs = [npc for npc in self.npcs if npc.rect.top <= self.level.bounds.bottom]
        self.check_contacts()
        self.projectile_manager.update(dt, self.level.bounds, self.hittables())
        if self.level.barriers_closed and not self.has_guards():
            self.open_barriers()
        if not self.player.is_alive:
            self.death_timer += dt
            if self.death_timer >= PLAYER_GAME_OVER_DELAY:
                self.show_end_screen(self.game_over)
        elif self.player.rect.top > self.level.bounds.bottom:
            self.respawn_player()
        elif self.at_ending():
            self.won = True
            self.player.win()
        self.camera.follow(self.player.rect)

    def update_win(self, dt):
        """Only the player moves, the rest of the level stays still"""
        self.player.update(dt, self.level.collider_grid)
        self.camera.follow(self.player.rect)
        self.win_timer += dt
        if self.win_timer >= PLAYER_WIN_DELAY:
            self.show_end_screen(self.win)

    def has_guards(self):
        return any(guard.is_alive and guard in self.npcs for guard in self.guards)

    def open_barriers(self):
        self.level.set_barriers(closed=False)
        self.projectile_manager.set_obstacles(self.level.ground)
        for npc in self.npcs:
            npc.use_nav_graph(self.entity_factory.open_nav_graph)

    def at_ending(self) -> bool:
        return self.player.rect.collideany(self.level.ending_grid.query(self.player.rect))

    def respawn_player(self):
        self.player.take_damage(PLAYER_FALL_DAMAGE)
        if self.player.is_alive:
            self.player.respawn_at(standing_at(self.level.spawn, PLAYER_SIZE))

    def check_contacts(self):
        for npc in self.npcs:
            if not npc.damage or not npc.is_alive or not self.player.rect.colliderect(npc.rect):
                continue
            if self.player.on_hit(npc) and self.player.is_alive:
                if npc.knockback is not None:
                    self.player.knock_back(npc)
                self.player.move_clear_of(npc.rect, self.level.ground)

    def render(self, surface) -> None:
        self.renderer.draw_world(surface)
        if self.level.barriers_closed:
            self.renderer.draw_barriers(surface, self.level.barriers)
        for npc in self.npcs:
            self.renderer.draw_npc(surface, npc, self.show_vision)
        # The player's projectiles go over the enemies'
        for projectile in sorted(self.projectile_manager.active(), key=lambda p: p.owner.team == TEAM_PLAYER):
            self.renderer.draw_projectile(surface, projectile)
        self.renderer.draw_player(surface, self.player, self.show_vision)
        self.draw_ui(surface)

    def draw_ui(self, surface):
        """UI coordinates stay on screen instead of passing through the camera"""
        self.ui_canvas.clear()
        hud_area = self.hud.draw(self.ui_canvas.surface, self.player)
        self.controls_menu.draw(self.ui_canvas.surface)
        if self.end_screen is not None:
            self.end_screen.draw(self.ui_canvas.surface)
        full_screen = self.controls_menu.is_open or self.end_screen is not None
        self.ui_canvas.present(surface, None if full_screen else hud_area)
