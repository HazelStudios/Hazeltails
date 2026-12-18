import pygame

from system.physics.geometry import Rect
from world.objects import WorldObject
from world.settings import TERRAIN_CUT_COLOR, TERRAIN_PATTERN_TILES, TERRAIN_SPRITE_DIR, TILE_SIZE

# Where the edges are in the image of a surface, counted in tiles. The pattern is between them
LEFT = TOP = 0
RIGHT = BOTTOM = TERRAIN_PATTERN_TILES + 1
IMAGE_SIDE = (TERRAIN_PATTERN_TILES + 2) * TILE_SIZE

Tiles = dict[tuple[int, int], WorldObject]  # object in each column and row


class Tileset:
    """Image of one surface, framed by its edges and corners"""

    def __init__(self, path):
        self.image = pygame.image.load(path).convert_alpha()
        if self.image.get_size() != (IMAGE_SIDE, IMAGE_SIDE):
            raise ValueError(f"{path.name} is {self.image.get_size()}, expected {(IMAGE_SIDE, IMAGE_SIDE)}")

    def draw_tile(self, target, column, row, side_edges, flat_edges):
        """Each side edge goes over the ones before"""
        position = (column * TILE_SIZE, row * TILE_SIZE)
        # +1 to accomodate the edge of the image
        pattern_x = 1 + column % TERRAIN_PATTERN_TILES
        pattern_y = 1 + row % TERRAIN_PATTERN_TILES

        self._draw_piece(target, position, pattern_x, pattern_y)
        for edge_y in flat_edges:
            self._draw_piece(target, position, pattern_x, edge_y)
        for edge_x in side_edges:
            self._draw_piece(target, position, edge_x, pattern_y)
        for edge_x in side_edges:  # a corner where two edges meet
            for edge_y in flat_edges:
                self._draw_piece(target, position, edge_x, edge_y)

    def _draw_piece(self, target, position, piece_x, piece_y):
        area = pygame.Rect(piece_x * TILE_SIZE, piece_y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        target.blit(self.image, position, area)


def build_terrain(bounds: Rect, objects: list[WorldObject]) -> pygame.Surface:
    """Draw the whole level on one image"""
    terrain = pygame.Surface(bounds.size).convert()
    terrain.fill(TERRAIN_CUT_COLOR)
    terrain.set_colorkey(TERRAIN_CUT_COLOR)

    tilesets = load_tilesets(objects)
    tiles = split_into_tiles(objects)

    for (column, row), item in tiles.items():
        side_edges = []
        if needs_edge(item, column - 1, row, tiles, bounds):
            side_edges.append(LEFT)
        if needs_edge(item, column + 1, row, tiles, bounds):
            side_edges.append(RIGHT)

        flat_edges = []
        if needs_edge(item, column, row - 1, tiles, bounds):
            flat_edges.append(TOP)
        if needs_edge(item, column, row + 1, tiles, bounds):
            flat_edges.append(BOTTOM)

        tilesets[item.surface].draw_tile(terrain, column, row, side_edges, flat_edges)
    return terrain


def load_tilesets(objects) -> dict[str, Tileset]:
    """The image has the name of the surface"""
    surfaces = {item.surface for item in objects}
    return {surface: Tileset(TERRAIN_SPRITE_DIR / f"{surface}.png") for surface in surfaces}


def split_into_tiles(objects) -> Tiles:
    """Undo the merge made for the collisions"""
    tiles = {}
    for item in objects:
        for x in range(item.rect.left, item.rect.right, TILE_SIZE):
            for y in range(item.rect.top, item.rect.bottom, TILE_SIZE):
                tiles[x // TILE_SIZE, y // TILE_SIZE] = item
    return tiles


def needs_edge(item, column, row, tiles: Tiles, bounds: Rect):
    """True if item ends where its neighbour begins"""
    if not bounds.collidepoint(column * TILE_SIZE, row * TILE_SIZE):
        return False  # the terrain goes on past the limits of the map
    neighbour = tiles.get((column, row))
    if neighbour is None:
        return True
    # If the ground is neighour to a non solid, it is also and edge
    return item.solid and not neighbour.solid
