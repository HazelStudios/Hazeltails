from system.patterns.spatial_grid import SpatialGrid
from system.physics.geometry import Rect
from world.objects import WorldObject


class ColliderGrid:

    def __init__(self, objects: list[WorldObject], cell_size: int):
        self.objects = objects
        self.grid = SpatialGrid(cell_size)
        for index, item in enumerate(objects):
            self.grid.insert(index, item.rect)

    def near(self, rect: Rect) -> list[WorldObject]:
        """Objects in the cells rect overlaps, in list order"""
        return [self.objects[index] for index in sorted(set(self.grid.query(rect)))]
