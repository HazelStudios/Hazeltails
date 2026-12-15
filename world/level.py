from system.collider_grid import ColliderGrid
from system.geometry import Rect
from system.settings import COLLISION_CELL_SIZE
from system.spatial_grid import SpatialGrid
from world.bitmap import load_bitmap
from world.objects import Ground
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
        self.objects = data.objects  # what the map shows
        self.colliders = self.objects + self._side_walls()  # what bodies collide with
        self.collider_grid = ColliderGrid(self.colliders, COLLISION_CELL_SIZE)
        self.ending_grid = SpatialGrid(COLLISION_CELL_SIZE)  # apart from the colliders, it does not stop bodies
        self.ending_grid.insert(self.ending, self.ending)
        self.ground = [item.rect for item in self.colliders if item.solid]  # blocks shots and sight too

    def _side_walls(self):
        """Invisible walls beside the map"""
        width, height = self.bounds.size
        return [Ground(Rect(x, -height, TILE_SIZE, height * 2), "stone") for x in (-TILE_SIZE, width)]
