from collections.abc import Callable

from entities.npc.npc import NPC
from system.pathfinding import PlatformNavGraph
from system.patterns.spatial_grid import SpatialGrid
from system.physics.collider_grid import ColliderGrid
from system.physics.geometry import Rect
from world.objects import NPCSpawn


class NPCManager:
    """Owns the NPCs of a level, the players they go after and the guards that keep the barriers closed"""

    def __init__(self, cell_size: int):
        self.npcs: list[NPC] = []
        self.guards: list[NPC] = []
        self.chased: list = []  # players the NPCs can go after, shared with them
        self.melee_targets = SpatialGrid(cell_size)  # the same players, for the NPCs' melee

    def __iter__(self):
        return iter(self.npcs)

    def spawn(self, build_npc: Callable[[NPCSpawn, list, SpatialGrid], NPC], spawns: list[NPCSpawn]) -> None:
        self.npcs = [build_npc(spawn, self.chased, self.melee_targets) for spawn in spawns]
        self.guards = [npc for npc, spawn in zip(self.npcs, spawns) if spawn.guard]

    def alive(self) -> list[NPC]:
        return [npc for npc in self.npcs if npc.is_alive]

    def set_players(self, players: list) -> None:
        self.chased[:] = players
        self.melee_targets.clear()
        for player in players:
            self.melee_targets.insert(player, player.rect)

    def update(self, dt: float, colliders: ColliderGrid, bounds: Rect) -> None:
        for npc in self.npcs:
            npc.update(dt, colliders)
        self.npcs = [npc for npc in self.npcs if npc.rect.top <= bounds.bottom]

    def has_guards(self) -> bool:
        """Whether any of the guards are alive and still in the level"""
        return any(guard.is_alive and guard in self.npcs for guard in self.guards)

    def use_nav_graph(self, nav_graph: PlatformNavGraph) -> None:
        """Give the NPCs the nav graph to use for pathfinding"""
        for npc in self.npcs:
            npc.use_nav_graph(nav_graph)

    def touch_players(self, ground: list[Rect]) -> None:
        """Contact damage and knockback to the players the NPCs walk into"""
        for player in self.chased:
            for npc in self.npcs:
                if not npc.damage or not npc.is_alive or not player.rect.colliderect(npc.rect):
                    continue
                if player.on_hit(npc) and player.is_alive:
                    if npc.knockback is not None:
                        player.knock_back(npc)
                    player.move_clear_of(npc.rect, ground)
