from collections.abc import Callable

import pygame
from constants import TEAM_PLAYER
from entities.player.settings import PLAYER_FALL_DAMAGE, PLAYER_GAME_OVER_DELAY, PLAYER_SIZE
from entities.player.weapons import WeaponEntry
from entities.projectile.manager import ProjectileManager
from entities.projectile.settings import PROJECTILE_POOL_SIZE
from scenes.base import Scene
from scenes.entity_factory import EntityFactory, standing_at
from scenes.level_renderer import LevelRenderer
from settings import KEY_BINDINGS, WINDOW_SIZE
from system.camera import Camera
from system.input_handler import InputHandler
from system.settings import COLLISION_CELL_SIZE
from system.spatial_grid import SpatialGrid
from ui.canvas import UICanvas
from ui.controls_menu import ControlsMenu
from ui.game_over import GameOverScreen
from ui.hud import PlayerHUD
from ui.settings import MENU_PAUSES_GAME, UI_SCALE
from world.level import Level
from world.levels import LevelEntry


class LevelScene(Scene):
    def __init__(self, entry: LevelEntry, weapon: WeaponEntry, on_exit: Callable[[], None]):
        self.level = Level(entry.path)
        self.on_exit = on_exit
        self.projectile_manager = ProjectileManager(PROJECTILE_POOL_SIZE, COLLISION_CELL_SIZE)
        self.projectile_manager.set_obstacles(self.level.ground)
        self.entity_factory = EntityFactory(self.level.colliders, self.projectile_manager, weapon)
        self.melee_targets = SpatialGrid(COLLISION_CELL_SIZE)
        self.npc_targets = SpatialGrid(COLLISION_CELL_SIZE)  # only the player, no friendly fire
        self.camera = Camera(WINDOW_SIZE, self.level.bounds)
        self.renderer = LevelRenderer(self.camera)
        self.input_handler = InputHandler()
        self.ui_canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.hud = PlayerHUD(ammo_icon_path=weapon.icon)
        self.controls_menu = ControlsMenu()
        self.game_over = GameOverScreen(self.reset, on_exit)
        self.show_vision = False
        self.paused = False
        self.reset()
        self.renderer.load_world(self.level, entry)
        self.renderer.load_sprites(self.player, self.npcs)

    def reset(self):
        self.projectile_manager.clear()
        self.player = self.entity_factory.build_player(self.level.spawn, self.melee_targets)
        self.npcs = [
            self.entity_factory.build_npc(spawn, self.player, self.npc_targets)
            for spawn in self.level.npc_spawns
        ]
        self.input_handler.clear()
        self.death_timer = 0.0
        self.game_over.close()
        self.camera.follow(self.player.rect)

    def set_menu_open(self, is_open):
        self.controls_menu.is_open = is_open
        self.paused = is_open and MENU_PAUSES_GAME
        self.input_handler.clear()

    def handle_event(self, event):
        if self.game_over.is_open:
            self.game_over.handle_event(event)
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.set_menu_open(True)
        elif event.type == pygame.KEYDOWN:
            if event.key in KEY_BINDINGS["pause"] or event.key in KEY_BINDINGS["menu_back"]:
                self.set_menu_open(not self.controls_menu.is_open)
            elif self.controls_menu.is_open and event.key in KEY_BINDINGS["exit_to_menu"]:
                self.on_exit()
            elif event.key in KEY_BINDINGS["restart"]:
                self.set_menu_open(False)
                self.reset()
            elif event.key in KEY_BINDINGS["toggle_vision"]:
                self.show_vision = not self.show_vision
            elif not self.paused:
                self.input_handler.handle_event(event)
        elif event.type == pygame.MOUSEBUTTONDOWN and not self.paused:
            self.input_handler.handle_event(event)

    def hittables(self) -> list:
        """Entities that attacks can currently hit"""
        return [entity for entity in [self.player, *self.npcs] if entity.is_alive]

    def update(self, dt):
        if self.paused or self.game_over.is_open:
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
        if not self.player.is_alive:
            self.death_timer += dt
            if self.death_timer >= PLAYER_GAME_OVER_DELAY:
                self.set_menu_open(False)
                self.game_over.open()
        elif self.player.rect.top > self.level.bounds.bottom:
            self.respawn_player()
        self.camera.follow(self.player.rect)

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

    def render(self, surface: pygame.Surface) -> None:
        self.renderer.draw_world(surface)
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
        self.game_over.draw(self.ui_canvas.surface)
        full_screen = self.controls_menu.is_open or self.game_over.is_open
        self.ui_canvas.present(surface, None if full_screen else hud_area)
