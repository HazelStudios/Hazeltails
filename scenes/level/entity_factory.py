"""Factory pattern: builds Hazel and the NPCs with everything they need"""
from collections.abc import Callable

from constants import ANIMATION_IDLE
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
    MELEE_ATTACK_SOUND,
    MELEE_ATTACK_STARTUP,
)
from entities.npc.flyweight import NPCFlyweight, NPCFlyweightFactory
from entities.npc.npc import NPC
from entities.npc.npc_types import NPC_TYPES
from entities.player.hazel import Hazel
from entities.player.loadout import PLAYER_WEAPONS, WeaponEntry
from entities.player.settings import PLAYER_ANIMATIONS, PLAYER_COLOR, PLAYER_SIZE
from entities.projectile.ammo import Ammo
from entities.projectile.flyweight import ProjectileFlyweight, ProjectileFlyweightFactory
from entities.projectile.manager import ProjectileManager
from entities.projectile.weapon import Weapon
from system.graphics.animation import Animator
from system.pathfinding import PlatformNavGraph
from system.patterns.spatial_grid import SpatialGrid
from system.physics.geometry import Rect
from world.objects import NPCSpawn, WorldObject


def standing_at(feet: tuple[int, int], size: tuple[int, int]) -> tuple[int, int]:
    """Top left corner of an entity of this size with its feet on that point"""
    x, y = feet
    width, height = size
    rect = Rect(0, 0, width, height)
    rect.set_midbottom(x, y)
    return rect.x, rect.y


def load_npc_flyweights() -> dict[str, NPCFlyweight]:
    """Every NPC a level can have, in the same order on both players' computers"""
    npc_factory = NPCFlyweightFactory(list(NPC_TYPES.values()))
    return {kind: npc_factory.get_flyweight(state) for kind, state in NPC_TYPES.items()}


def projectile_flyweights(npc_flyweights: dict[str, NPCFlyweight]) -> list[ProjectileFlyweight]:
    """Every projectile a level can have, in the same order on both players' computers"""
    factory = ProjectileFlyweightFactory()
    flyweights = [factory.get_flyweight(entry.projectile) for entry in PLAYER_WEAPONS if entry.projectile is not None]
    flyweights += [flyweight.ranged.projectile for flyweight in npc_flyweights.values() if flyweight.ranged is not None]
    return list(dict.fromkeys(flyweights))


class EntityFactory:
    """Builds the player and the NPCs of a level, with their weapons and shared data"""

    def __init__(
        self,
        objects: list[WorldObject],
        barriers: list[WorldObject],
        projectile_manager: ProjectileManager,
        play_sound: Callable[[str, Rect], None],  # the sound and where it happened
    ):
        self.projectile_manager = projectile_manager
        self.play_sound = play_sound
        self.projectile_factory = ProjectileFlyweightFactory()
        self.npc_flyweights = load_npc_flyweights()
        # Both are built while loading, it would stop the game if done when the barriers open
        known_jumps: dict[tuple, bool] = {}
        self.open_nav_graph = self._build_nav_graph(objects, known_jumps)
        self.nav_graph = self._build_nav_graph(objects + barriers, known_jumps) if barriers else self.open_nav_graph
        self.melee_stats = MeleeStats(
            range=MELEE_ATTACK_RANGE,
            size=MELEE_ATTACK_SIZE,
            startup=MELEE_ATTACK_STARTUP,
            active=MELEE_ATTACK_ACTIVE,
            recovery=MELEE_ATTACK_RECOVERY,
            cooldown=MELEE_ATTACK_COOLDOWN,
            offset=MELEE_ATTACK_OFFSET,
            damage=MELEE_ATTACK_DAMAGE,
            sound=MELEE_ATTACK_SOUND,
        )

    def _build_nav_graph(self, objects: list[WorldObject], known_jumps: dict[tuple, bool]) -> PlatformNavGraph:
        stalker = self.npc_flyweights["stalker"]
        movement = stalker.movement
        return PlatformNavGraph(objects, stalker.size, movement.speed, movement.jump_speed, known_jumps)

    def build_player(
        self,
        feet: tuple[int, int],
        entry: WeaponEntry,
        melee_targets: SpatialGrid,
        color: tuple[int, int, int] = PLAYER_COLOR,
    ) -> Hazel:
        projectile = self.projectile_factory.get_flyweight(entry.projectile)
        weapon = Weapon(projectile, self.projectile_manager, Ammo(entry.max_ammo))
        melee = MeleeWeapon(self.melee_stats, melee_targets)
        animator = Animator(PLAYER_ANIMATIONS, ANIMATION_IDLE)
        player = Hazel(standing_at(feet, PLAYER_SIZE), weapon, melee, animator, color,
                       lambda name: self.play_sound(name, player.rect))
        return player

    def build_npc(self, spawn: NPCSpawn, targets: list[Hazel], melee_targets: SpatialGrid) -> NPC:
        if spawn.kind not in self.npc_flyweights:
            raise ValueError(f"Unknown NPC kind '{spawn.kind}', expected one of {sorted(self.npc_flyweights)}")
        flyweight = self.npc_flyweights[spawn.kind]
        melee = MeleeWeapon(flyweight.melee, melee_targets) if flyweight.melee is not None else None
        weapon = Weapon(flyweight.ranged.projectile, self.projectile_manager) if flyweight.ranged is not None else None
        clips = flyweight.sprites.clips if flyweight.sprites is not None else {}
        npc = NPC(
            spawn=standing_at(spawn.position, flyweight.size),
            flyweight=flyweight,
            nav_graph=self.nav_graph,
            targets=targets,
            animator=Animator(clips, ANIMATION_IDLE),
            play_sound=lambda name: self.play_sound(name, npc.rect),
            melee=melee,
            weapon=weapon,
            facing=spawn.facing,
            kind=spawn.kind,
        )
        return npc
