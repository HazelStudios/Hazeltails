from system.patterns.spatial_grid import SpatialGrid
from system.physics.collider_grid import ColliderGrid
from system.physics.geometry import Rect
from system.settings import COLLISION_CELL_SIZE
from world.bitmap import load_bitmap
from world.objects import Barrier, Ground, WorldObject
from world.settings import TILE_SIZE

class Level:
    """Level geometry and spawns, read from a bitmap"""

    def __init__(self, path):
        data = load_bitmap(path)
        width, height = data.size
        self.bounds = Rect(0, 0, width, height)
        self.spawn = data.spawn
        self.ending = data.ending
        self.npc_spawns = data.npc_spawns
        self.barriers = [item for item in data.objects if isinstance(item, Barrier)]
        self.objects = [item for item in data.objects if not isinstance(item, Barrier)]  # the terrain, it never changes
        self.fixed_colliders = self.objects + self._side_walls()
        self.ending_grid = SpatialGrid(COLLISION_CELL_SIZE)  # apart from the colliders, it does not stop bodies
        self.ending_grid.insert(self.ending, self.ending)
        self.set_barriers(closed=True)

    def set_barriers(self, closed: bool):
        self.barriers_closed = closed and bool(self.barriers)
        colliders: list[WorldObject] = self.fixed_colliders + (self.barriers if closed else [])
        self.collider_grid = ColliderGrid(colliders, COLLISION_CELL_SIZE)  # what bodies collide with
        self.ground = [item.rect for item in colliders if item.solid]  # blocks shots

    def _side_walls(self):
        """Invisible walls beside the map"""
        width, height = self.bounds.size
        return [Ground(Rect(x, -height, TILE_SIZE, height * 2), "stone") for x in (-TILE_SIZE, width)]
