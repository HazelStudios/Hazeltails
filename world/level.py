import pygame
from system.collider_grid import ColliderGrid
from system.settings import COLLISION_CELL_SIZE
from world.bitmap import load_bitmap
from world.objects import Ground
from world.settings import TILE_SIZE

class Level:
    """Level geometry and spawns, read from a bitmap"""

    def __init__(self, path):
        data = load_bitmap(path)
        self.bounds = pygame.Rect((0, 0), data.size)
        self.spawn = data.spawn
        self.npc_spawns = data.npc_spawns
        self.objects = data.objects  # what the map shows
        self.colliders = self.objects + self._side_walls()  # what bodies collide with
        self.collider_grid = ColliderGrid(self.colliders, COLLISION_CELL_SIZE)
        self.ground = [item.rect for item in self.colliders if item.solid]  # blocks shots and sight too

    def _side_walls(self):
        """Invisible walls beside the map"""
        width, height = self.bounds.size
        return [Ground(pygame.Rect(x, -height, TILE_SIZE, height * 2), "stone") for x in (-TILE_SIZE, width)]
