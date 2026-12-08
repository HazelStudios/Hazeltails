import pygame
from entities.player.constants import ACTION_JUMP
from entities.player.settings import (
    PLAYER_AMMO_TEXT_POSITION,
    PLAYER_HEALTH_BAR_POSITION,
    PLAYER_HEALTH_BAR_SIZE,
    PLAYER_RESPAWN_DELAY,
)
from entities.projectile.manager import ProjectileManager
from entities.projectile.settings import PROJECTILE_POOL_SIZE
from scenes.base import Scene
from scenes.entity_factory import EntityFactory
from scenes.level_renderer import LevelRenderer, draw_health_bar
from settings import KEY_BINDINGS, PAUSE_TEXT_POSITION, TEXT_COLOR, WINDOW_SIZE
from system.camera import Camera
from system.input_handler import InputHandler
from system.settings import COLLISION_CELL_SIZE
from system.spatial_grid import SpatialGrid
from world.level import Level
from world.settings import FIRST_LEVEL


class LevelScene(Scene):
    def __init__(self):
        self.level = Level(FIRST_LEVEL)
        self.projectile_manager = ProjectileManager(PROJECTILE_POOL_SIZE, COLLISION_CELL_SIZE)
        self.projectile_manager.set_obstacles(self.level.ground)
        self.entity_factory = EntityFactory(self.level.colliders, self.projectile_manager)
        self.melee_targets = SpatialGrid(COLLISION_CELL_SIZE)
        self.npc_targets = SpatialGrid(COLLISION_CELL_SIZE)  # only the player, no friendly fire
        self.camera = Camera(WINDOW_SIZE, self.level.bounds)
        self.renderer = LevelRenderer(self.camera)
        self.input_handler = InputHandler()
        self.font = pygame.font.Font(None, 26)
        labels = {
            action: "/".join(pygame.key.name(key) for key in keys) or "-"
            for action, keys in KEY_BINDINGS.items()
        }
        self.help_text = self.font.render(
            f"{labels['move_left']}, {labels['move_right']}: move | "
            f"{labels[ACTION_JUMP]}: jump | {labels['shoot']}/mouse1: shoot | "
            f"{labels['melee_attack']}/mouse2: melee |{labels['toggle_vision']}: npc vision | "
            f"{labels['pause']}: pause | {labels['restart']}: restart | "
            f"{labels['quit']}: quit",
            True,
            TEXT_COLOR,
        )
        self.pause_text = self.font.render(
            f"Paused - press {labels['pause']} to resume", True, TEXT_COLOR
        )
        self.death_text = self.font.render("You died", True, TEXT_COLOR)
        self.show_vision = False
        self.reset()

    def reset(self):
        self.projectile_manager.clear()
        self.player = self.entity_factory.build_player(self.level.spawn, self.melee_targets)
        self.npcs = [
            self.entity_factory.build_npc(spawn, self.player, self.npc_targets)
            for spawn in self.level.npc_spawns
        ]
        self.input_handler.clear()
        self.death_timer = 0.0
        self.paused = False
        self.camera.follow(self.player.rect)

    def handle_event(self, event):
        if event.type == pygame.WINDOWFOCUSLOST:
            self.paused = True
            self.input_handler.clear()
        elif event.type == pygame.KEYDOWN:
            if event.key in KEY_BINDINGS["pause"]:
                self.paused = not self.paused
                self.input_handler.clear()
            elif event.key in KEY_BINDINGS["restart"]:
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
        if self.paused:
            return
        # Melee swings happen inside player.update, so the grid must be ready before it
        self.melee_targets.clear()
        for target in self.hittables():
            self.melee_targets.insert(target, target.rect)
        for command in self.input_handler.get_commands():
            command.execute(self.player)
        self.player.update(dt, self.level.colliders)
        self.npc_targets.clear()
        if self.player.is_alive:
            self.npc_targets.insert(self.player, self.player.rect)
        for npc in self.npcs:
            npc.update(dt, self.level.colliders)
            if npc.is_alive and npc.rect.top > self.level.bounds.bottom:
                npc.respawn()
        self.check_contacts()
        self.projectile_manager.update(dt, self.level.bounds, self.hittables())
        if not self.player.is_alive:
            self.death_timer += dt
            if self.death_timer >= PLAYER_RESPAWN_DELAY:
                self.reset()
        elif self.player.rect.top > self.level.bounds.bottom:
            self.reset()
        self.camera.follow(self.player.rect)

    def check_contacts(self):
        for npc in self.npcs:
            if not npc.damage or not npc.is_alive or not self.player.rect.colliderect(npc.rect):
                continue
            if self.player.on_hit(npc) and self.player.is_alive:
                if npc.knockback is not None:
                    self.player.knock_back(npc)
                self.player.move_clear_of(npc.rect, self.level.ground)

    def render(self, surface: pygame.Surface) -> None:
        self.renderer.draw_world(surface, self.level.objects)
        for npc in self.npcs:
            self.renderer.draw_npc(surface, npc, self.show_vision)
        for projectile in self.projectile_manager.active():
            self.renderer.draw_projectile(surface, projectile)
        self.renderer.draw_player(surface, self.player)
        # HUD coordinates stay on screen instead of passing through the camera.
        surface.blit(self.help_text, (16, 16))
        player_bar = pygame.Rect(PLAYER_HEALTH_BAR_POSITION, PLAYER_HEALTH_BAR_SIZE)
        draw_health_bar(surface, player_bar, self.player.health)
        ammo = self.player.weapon.ammo
        ammo_text = self.font.render(f"Ammo: {ammo.current}/{ammo.capacity}", True, TEXT_COLOR)
        surface.blit(ammo_text, PLAYER_AMMO_TEXT_POSITION)
        if self.paused:
            surface.blit(self.pause_text, PAUSE_TEXT_POSITION)
        if not self.player.is_alive:
            center = surface.get_rect().center
            surface.blit(self.death_text, self.death_text.get_rect(center=center))
