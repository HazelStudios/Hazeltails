import pygame
from entities.player.constants import ACTION_JUMP
from entities.melee.melee_stats import MeleeStats
from entities.melee.melee_weapon import MeleeWeapon
from entities.npc.flyweight import NPCFlyweightFactory
from entities.npc.npc import NPC
from entities.player.hazel import Hazel
from entities.projectile.flyweight import ProjectileFlyweightFactory
from entities.projectile.ammo import Ammo
from entities.projectile.manager import ProjectileManager
from entities.projectile.weapon import Weapon
from scenes.base import Scene
from settings import (
    HEALTH_BAR_BACKGROUND_COLOR,
    HEALTH_BAR_BORDER_COLOR,
    HEALTH_BAR_COLOR,
    KEY_BINDINGS,
    PAUSE_TEXT_POSITION,
    TEXT_COLOR,
    WINDOW_SIZE,
)
from entities.settings import HIT_FLASH_COLOR
from entities.melee.settings import (
    MELEE_ATTACK_ACTIVE,
    MELEE_ATTACK_COLOR,
    MELEE_ATTACK_COOLDOWN,
    MELEE_ATTACK_DAMAGE,
    MELEE_ATTACK_RANGE,
    MELEE_ATTACK_OFFSET,
    MELEE_ATTACK_RECOVERY,
    MELEE_ATTACK_SIZE,
    MELEE_ATTACK_STARTUP,
)
from entities.npc.settings import (
    NPC_ATTACK_DECISION_COLOR,
    NPC_HEALTH_BAR_GAP,
    NPC_HEALTH_BAR_SIZE,
    NPC_TYPES,
    NPC_VISION_COLOR,
)
from entities.player.settings import (
    PLAYER_AMMO_TEXT_POSITION,
    PLAYER_COLOR,
    PLAYER_HEALTH_BAR_POSITION,
    PLAYER_HEALTH_BAR_SIZE,
    PLAYER_MAX_AMMO,
    PLAYER_RESPAWN_DELAY,
)
from entities.projectile.settings import (
    PROJECTILE_AMMO_REPLENISH,
    PROJECTILE_COLOR,
    PROJECTILE_COOLDOWN,
    PROJECTILE_DAMAGE,
    PROJECTILE_LIFETIME,
    PROJECTILE_POOL_SIZE,
    PROJECTILE_RADIUS,
    PROJECTILE_SPEED,
)
from system.camera import Camera
from system.settings import COLLISION_CELL_SIZE
from system.input_handler import InputHandler
from system.pathfinding import PlatformNavGraph
from system.spatial_grid import SpatialGrid
from world.level import Level, NPCSpawn
from world.settings import BACKGROUND_COLOR, PLATFORM_COLOR


class LevelScene(Scene):
    def __init__(self):
        self.level = Level()
        self.npc_factory = NPCFlyweightFactory(list(NPC_TYPES.values()))
        self.npc_flyweights = {kind: self.npc_factory.get_flyweight(state) for kind, state in NPC_TYPES.items()}
        self.stalker_flyweight = self.npc_flyweights["stalker"]
        self.nav_graph = PlatformNavGraph(
            self.level.platforms,
            self.stalker_flyweight.size,
            self.stalker_flyweight.movement.speed,
            self.stalker_flyweight.movement.jump_speed,
        )
        self.projectile_flyweight = ProjectileFlyweightFactory().get_flyweight({
            "radius": PROJECTILE_RADIUS,
            "speed": PROJECTILE_SPEED,
            "lifetime": PROJECTILE_LIFETIME,
            "cooldown": PROJECTILE_COOLDOWN,
            "color": PROJECTILE_COLOR,
            "damage": PROJECTILE_DAMAGE,
            "ammo_replenish": PROJECTILE_AMMO_REPLENISH,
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
        weapon = Weapon(self.projectile_flyweight, self.projectile_manager, Ammo(PLAYER_MAX_AMMO))
        melee = MeleeWeapon(self.melee_stats, self.melee_targets)
        self.player = Hazel(self.level.spawn, weapon, melee)
        self.npcs = [self.build_npc(spawn) for spawn in self.level.npc_spawns]
        self.input_handler.clear()
        self.death_timer = 0.0
        self.paused = False
        self.camera.follow(self.player.rect)

    def build_npc(self, spawn: NPCSpawn) -> NPC:
        if spawn.kind not in self.npc_flyweights:
            raise ValueError(f"Unknown NPC kind '{spawn.kind}', expected one of {sorted(self.npc_flyweights)}")
        flyweight = self.npc_flyweights[spawn.kind]
        melee = MeleeWeapon(flyweight.melee, self.npc_targets) if flyweight.melee is not None else None
        weapon = Weapon(flyweight.ranged.projectile, self.projectile_manager) if flyweight.ranged is not None else None
        return NPC(
            spawn=spawn.position,
            flyweight=flyweight,
            nav_graph=self.nav_graph,
            target=self.player,
            melee=melee,
            weapon=weapon,
            facing=spawn.facing,
        )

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
            harmless = not npc.damage and npc.knockback is None
            if harmless or not npc.is_alive or not self.player.rect.colliderect(npc.rect):
                continue
            if npc.damage:
                self.player.on_hit(npc)
            if npc.knockback is not None and self.player.is_alive and self.player.knock_back(npc):
                self.player.move_clear_of(npc.rect, self.level.platforms)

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
                pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(npc.perception.vision_rect()), 1)
                if npc.melee is not None:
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
        ammo = self.player.weapon.ammo
        ammo_text = self.font.render(f"Ammo: {ammo.current}/{ammo.capacity}", True, TEXT_COLOR)
        surface.blit(ammo_text, PLAYER_AMMO_TEXT_POSITION)
        if self.paused:
            surface.blit(self.pause_text, PAUSE_TEXT_POSITION)
        if not self.player.is_alive:
            center = surface.get_rect().center
            surface.blit(self.death_text, self.death_text.get_rect(center=center))

    def draw_melee(self, surface, entity) -> None:
        """Debug outline of the hitbox while the attack is running"""
        if entity.melee is None or entity.fsm.current is not entity.attack_state:
            return
        if not entity.melee.is_active(entity.attack_timer):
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
