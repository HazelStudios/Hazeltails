import pygame

from entities.melee.melee_stats import MeleeStats
from entities.melee.melee_weapon import MeleeWeapon
from entities.melee.settings import (
    MELEE_ATTACK_ACTIVE,
    MELEE_ATTACK_COOLDOWN,
    MELEE_ATTACK_DAMAGE,
    MELEE_ATTACK_OFFSET,
    MELEE_ATTACK_RANGE,
    MELEE_ATTACK_RECOVERY,
    MELEE_ATTACK_SIZE,
    MELEE_ATTACK_STARTUP,
)
from entities.npc.flyweight import NPCFlyweightFactory
from entities.npc.npc import NPC
from entities.npc.settings import NPC_TYPES
from constants import ANIMATION_IDLE
from entities.player.hazel import Hazel
from entities.player.settings import PLAYER_ANIMATIONS, PLAYER_COLOR, PLAYER_MAX_AMMO, PLAYER_SIZE
from entities.projectile.ammo import Ammo
from entities.projectile.flyweight import ProjectileFlyweightFactory
from entities.projectile.manager import ProjectileManager
from entities.projectile.settings import (
    PROJECTILE_AMMO_REPLENISH,
    PROJECTILE_COLOR,
    PROJECTILE_COOLDOWN,
    PROJECTILE_DAMAGE,
    PROJECTILE_LIFETIME,
    PROJECTILE_RADIUS,
    PROJECTILE_SPEED,
    PROJECTILE_SPRITE,
)
from entities.projectile.weapon import Weapon
from system.animation import Animator, build_clips
from system.pathfinding import PlatformNavGraph
from system.spatial_grid import SpatialGrid
from world.objects import NPCSpawn, WorldObject


def standing_at(feet: tuple[int, int], size: tuple[int, int]) -> tuple[int, int]:
    """Top left corner of an entity of this size with its feet on that point"""
    rect = pygame.Rect((0, 0), size)
    rect.midbottom = feet
    return rect.topleft


class EntityFactory:
    """Builds the player and the NPCs of a level, with their weapons and shared data"""

    def __init__(self, objects: list[WorldObject], projectile_manager: ProjectileManager):
        self.projectile_manager = projectile_manager
        npc_factory = NPCFlyweightFactory(list(NPC_TYPES.values()))
        self.npc_flyweights = {kind: npc_factory.get_flyweight(state) for kind, state in NPC_TYPES.items()}
        stalker = self.npc_flyweights["stalker"]
        self.nav_graph = PlatformNavGraph(
            objects,
            stalker.size,
            stalker.movement.speed,
            stalker.movement.jump_speed,
        )
        self.projectile_flyweight = ProjectileFlyweightFactory().get_flyweight({
            "radius": PROJECTILE_RADIUS,
            "speed": PROJECTILE_SPEED,
            "lifetime": PROJECTILE_LIFETIME,
            "cooldown": PROJECTILE_COOLDOWN,
            "color": PROJECTILE_COLOR,
            "damage": PROJECTILE_DAMAGE,
            "ammo_replenish": PROJECTILE_AMMO_REPLENISH,
            "sprite": PROJECTILE_SPRITE,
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
        melee_phases = (self.melee_stats.startup, self.melee_stats.active, self.melee_stats.recovery)
        self.player_clips = build_clips(PLAYER_ANIMATIONS, melee_phases)

    def build_player(
        self, feet: tuple[int, int], melee_targets: SpatialGrid, color: tuple[int, int, int] = PLAYER_COLOR
    ) -> Hazel:
        weapon = Weapon(self.projectile_flyweight, self.projectile_manager, Ammo(PLAYER_MAX_AMMO))
        melee = MeleeWeapon(self.melee_stats, melee_targets)
        animator = Animator(self.player_clips, ANIMATION_IDLE)
        return Hazel(standing_at(feet, PLAYER_SIZE), weapon, melee, animator, color)

    def build_npc(self, spawn: NPCSpawn, target: Hazel, melee_targets: SpatialGrid) -> NPC:
        if spawn.kind not in self.npc_flyweights:
            raise ValueError(f"Unknown NPC kind '{spawn.kind}', expected one of {sorted(self.npc_flyweights)}")
        flyweight = self.npc_flyweights[spawn.kind]
        melee = MeleeWeapon(flyweight.melee, melee_targets) if flyweight.melee is not None else None
        weapon = Weapon(flyweight.ranged.projectile, self.projectile_manager) if flyweight.ranged is not None else None
        return NPC(
            spawn=standing_at(spawn.position, flyweight.size),
            flyweight=flyweight,
            nav_graph=self.nav_graph,
            target=target,
            melee=melee,
            weapon=weapon,
            facing=spawn.facing,
        )
