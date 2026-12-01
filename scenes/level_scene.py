import pygame
from constants import ACTION_JUMP
from entities.melee.melee_stats import MeleeStats
from entities.melee.melee_weapon import MeleeWeapon
from entities.npc.flyweight import NPCFlyweightFactory
from entities.npc.npc import NPC
from entities.player.hazel import Hazel
from entities.projectile.flyweight import ProjectileFlyweightFactory
from entities.projectile.manager import ProjectileManager
from entities.projectile.weapon import Weapon
from scenes.base import Scene
from settings import (
    BACKGROUND_COLOR,
    COLLISION_CELL_SIZE,
    HEALTH_BAR_BACKGROUND_COLOR,
    HEALTH_BAR_BORDER_COLOR,
    HEALTH_BAR_COLOR,
    HIT_FLASH_COLOR,
    KEY_BINDINGS,
    MELEE_ATTACK_ACTIVE,
    MELEE_ATTACK_COLOR,
    MELEE_ATTACK_COOLDOWN,
    MELEE_ATTACK_DAMAGE,
    MELEE_ATTACK_KNOCKBACK_SPEED,
    MELEE_ATTACK_KNOCKBACK_TIME,
    MELEE_ATTACK_RANGE,
    MELEE_ATTACK_OFFSET,
    MELEE_ATTACK_RECOVERY,
    MELEE_ATTACK_SIZE,
    MELEE_ATTACK_STARTUP,
    NPC_ATTACK_ACTIVE,
    NPC_ATTACK_COOLDOWN,
    NPC_ATTACK_DAMAGE,
    NPC_ATTACK_DECISION_COLOR,
    NPC_ATTACK_OFFSET,
    NPC_ATTACK_RANGE,
    NPC_ATTACK_RECOVERY,
    NPC_ATTACK_SIZE,
    NPC_ATTACK_STARTUP,
    NPC_HEALTH_BAR_GAP,
    NPC_HEALTH_BAR_SIZE,
    NPC_STALKER,
    NPC_VISION_COLOR,
    PAUSE_TEXT_POSITION,
    PLATFORM_COLOR,
    PLAYER_COLOR,
    PLAYER_HEALTH_BAR_POSITION,
    PLAYER_HEALTH_BAR_SIZE,
    PLAYER_RESPAWN_DELAY,
    PROJECTILE_COLOR,
    PROJECTILE_COOLDOWN,
    PROJECTILE_DAMAGE,
    PROJECTILE_LIFETIME,
    PROJECTILE_POOL_SIZE,
    PROJECTILE_RADIUS,
    PROJECTILE_SPEED,
    TEXT_COLOR,
    WINDOW_SIZE,
)
from system.camera import Camera
from system.input_handler import InputHandler
from system.pathfinding import PlatformNavGraph
from system.spatial_grid import SpatialGrid
from world.level import Level


class LevelScene(Scene):
    def __init__(self):
        self.level = Level()
        self.npc_factory = NPCFlyweightFactory([NPC_STALKER])
        self.stalker_flyweight = self.npc_factory.get_flyweight(NPC_STALKER)
        self.nav_graph = PlatformNavGraph(
            self.level.platforms,
            self.stalker_flyweight.size,
            self.stalker_flyweight.speed,
            self.stalker_flyweight.jump_speed,
        )
        self.projectile_flyweight = ProjectileFlyweightFactory().get_flyweight({
            "radius": PROJECTILE_RADIUS,
            "speed": PROJECTILE_SPEED,
            "lifetime": PROJECTILE_LIFETIME,
            "cooldown": PROJECTILE_COOLDOWN,
            "color": PROJECTILE_COLOR,
            "damage": PROJECTILE_DAMAGE,
        })
        self.melee_stats = MeleeStats(
            range=MELEE_ATTACK_RANGE,
            size=MELEE_ATTACK_SIZE,
            startup=MELEE_ATTACK_STARTUP,
            active=MELEE_ATTACK_ACTIVE,
            recovery=MELEE_ATTACK_RECOVERY,
            cooldown=MELEE_ATTACK_COOLDOWN,
            offset=MELEE_ATTACK_OFFSET,
            damage=MELEE_ATTACK_DAMAGE,
            knockback_speed=MELEE_ATTACK_KNOCKBACK_SPEED,
            knockback_time=MELEE_ATTACK_KNOCKBACK_TIME,
        )
        self.npc_melee_stats = MeleeStats(
            range=NPC_ATTACK_RANGE,
            size=NPC_ATTACK_SIZE,
            startup=NPC_ATTACK_STARTUP,
            active=NPC_ATTACK_ACTIVE,
            recovery=NPC_ATTACK_RECOVERY,
            cooldown=NPC_ATTACK_COOLDOWN,
            offset=NPC_ATTACK_OFFSET,
            damage=NPC_ATTACK_DAMAGE,
            knockback_speed=0.0,
            knockback_time=0.0,
        )
        self.projectile_manager = ProjectileManager(PROJECTILE_POOL_SIZE, COLLISION_CELL_SIZE)
        self.projectile_manager.set_obstacles(self.level.platforms)
        self.melee_targets = SpatialGrid(COLLISION_CELL_SIZE)
        self.npc_targets = SpatialGrid(COLLISION_CELL_SIZE)  # only the player, no friendly fire
        self.camera = Camera(WINDOW_SIZE, self.level.bounds)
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
        weapon = Weapon(self.projectile_flyweight, self.projectile_manager)
        melee = MeleeWeapon(self.melee_stats, self.melee_targets)
        self.player = Hazel(self.level.spawn, weapon, melee)
        self.npcs = [
            NPC(
                spawn=self.level.npc_spawn,
                flyweight=self.stalker_flyweight,
                nav_graph=self.nav_graph,
                target=self.player,
                melee=MeleeWeapon(self.npc_melee_stats, self.npc_targets),
            )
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
        self.player.update(dt, self.level.platforms)
        self.npc_targets.clear()
        if self.player.is_alive:
            self.npc_targets.insert(self.player, self.player.rect)
        for npc in self.npcs:
            npc.update(dt, self.level.platforms)
            if npc.is_alive and npc.rect.top > self.level.bounds.bottom:
                npc.respawn()
        self.projectile_manager.update(dt, self.level.bounds, self.hittables())
        if not self.player.is_alive:
            self.death_timer += dt
            if self.death_timer >= PLAYER_RESPAWN_DELAY:
                self.reset()
        elif self.player.rect.top > self.level.bounds.bottom:
            self.reset()
        self.camera.follow(self.player.rect)

    def render(self, surface: pygame.Surface) -> None:
        surface.fill(BACKGROUND_COLOR)
        for platform in self.level.get_platforms():
            pygame.draw.rect(surface, PLATFORM_COLOR, self.camera.apply(platform))
        for npc in self.npcs:
            if not npc.is_alive:
                continue
            pygame.draw.rect(surface, npc.flyweight.color, self.camera.apply(npc.rect))
            self.draw_hit(surface, npc)
            self.draw_npc_health(surface, npc)
            self.draw_melee(surface, npc)
            if self.show_vision:
                pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(npc.vision_rect()), 1)
                decision = self.camera.apply(npc.decision_rect(npc.facing))
                pygame.draw.rect(surface, NPC_ATTACK_DECISION_COLOR, decision, 1)
        for projectile in self.projectile_manager.active():
            pygame.draw.circle(surface, projectile.flyweight.color, self.camera.apply(projectile.rect).center, projectile.flyweight.radius)
        if self.player.is_alive:
            pygame.draw.rect(surface, PLAYER_COLOR, self.camera.apply(self.player.rect))
            self.draw_hit(surface, self.player)
            self.draw_melee(surface, self.player)
        # HUD coordinates stay on screen instead of passing through the camera.
        surface.blit(self.help_text, (16, 16))
        player_bar = pygame.Rect(PLAYER_HEALTH_BAR_POSITION, PLAYER_HEALTH_BAR_SIZE)
        self.draw_health_bar(surface, player_bar, self.player.health)
        if self.paused:
            surface.blit(self.pause_text, PAUSE_TEXT_POSITION)
        if not self.player.is_alive:
            center = surface.get_rect().center
            surface.blit(self.death_text, self.death_text.get_rect(center=center))

    def draw_melee(self, surface, entity) -> None:
        """Debug outline of the hitbox while the attack is running"""
        if entity.fsm.current is not entity.attack_state or not entity.melee.is_active(entity.attack_timer):
            return
        # Replace with the attack animation later
        pygame.draw.rect(surface, MELEE_ATTACK_COLOR, self.camera.apply(entity.melee.hitbox(entity)), 1)

    def draw_npc_health(self, surface, npc) -> None:
        npc_rect = self.camera.apply(npc.rect)
        bar = pygame.Rect((0, 0), NPC_HEALTH_BAR_SIZE)
        bar.midbottom = (npc_rect.centerx, npc_rect.top - NPC_HEALTH_BAR_GAP)
        self.draw_health_bar(surface, bar, npc.health)

    def draw_health_bar(self, surface, rect: pygame.Rect, health) -> None:
        pygame.draw.rect(surface, HEALTH_BAR_BACKGROUND_COLOR, rect)
        fill = rect.copy()
        fill.width = round(rect.width * health.ratio)
        pygame.draw.rect(surface, HEALTH_BAR_COLOR, fill)
        pygame.draw.rect(surface, HEALTH_BAR_BORDER_COLOR, rect, 1)

    def draw_hit(self, surface, entity) -> None:
        if entity.hit_flash_timer <= 0:
            return
        rect = self.camera.apply(entity.rect)
        flash = pygame.Surface(rect.size, pygame.SRCALPHA)
        flash.fill(HIT_FLASH_COLOR)
        surface.blit(flash, rect)
