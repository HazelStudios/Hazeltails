import pygame
from dataclasses import dataclass
from pathlib import Path
from system.physics.geometry import Rect
from world.objects import Barrier, Ground, NPCSpawn, Platform, WorldObject
from world.settings import (
    BARRIER_TILE,
    EMPTY_TILE,
    ENDING_TILE,
    GROUND_TILES,
    GUARD_SPAWN_TILES,
    NPC_SPAWN_TILES,
    PLATFORM_TILES,
    PLAYER_SPAWN_TILE,
    TILE_SIZE,
)

TileKind = tuple[type[WorldObject], str]  # object type and surface

OBJECT_TILES: dict[tuple[int, int, int], TileKind] = {
    **{color: (Ground, surface) for color, surface in GROUND_TILES.items()},
    **{color: (Platform, surface) for color, surface in PLATFORM_TILES.items()},
    BARRIER_TILE: (Barrier, "planks"),
}


@dataclass(frozen=True)
class LevelData:
    size: tuple[int, int]
    spawn: tuple[int, int]
    ending: Rect
    npc_spawns: list[NPCSpawn]
    objects: list[WorldObject]


def load_bitmap(path: Path) -> LevelData:
    """Read a level drawn as an image, one pixel for each tile"""
    image = pygame.image.load(path)
    columns, rows = image.get_size()
    tiles: dict[tuple[int, int], TileKind] = {}
    spawns: list[tuple[int, int]] = []
    endings: list[Rect] = []
    npc_spawns: list[NPCSpawn] = []

    for row in range(rows):
        for column in range(columns):
            *rgb, alpha = image.get_at((column, row))
            color = tuple(rgb)
            if alpha == 0 or color == EMPTY_TILE:
                continue
            feet = (column * TILE_SIZE + TILE_SIZE // 2, (row + 1) * TILE_SIZE)
            if color in OBJECT_TILES:
                tiles[column, row] = OBJECT_TILES[color]
            elif color == PLAYER_SPAWN_TILE:
                spawns.append(feet)
            elif color == ENDING_TILE:
                endings.append(Rect(column * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            elif color in NPC_SPAWN_TILES:
                kind, facing = NPC_SPAWN_TILES[color]
                npc_spawns.append(NPCSpawn(kind, feet, facing))
            elif color in GUARD_SPAWN_TILES:
                kind, facing = GUARD_SPAWN_TILES[color]
                npc_spawns.append(NPCSpawn(kind, feet, facing, guard=True))
            else:
                raise ValueError(f"{path}: unknown color {color} at pixel ({column}, {row})")

    if len(spawns) != 1:
        raise ValueError(f"{path}: expected exactly 1 player spawn, found {len(spawns)}")
    if len(endings) != 1:
        raise ValueError(f"{path}: expected exactly 1 ending, found {len(endings)}")
    has_barriers = OBJECT_TILES[BARRIER_TILE] in tiles.values()
    has_guards = any(spawn.guard for spawn in npc_spawns)
    if has_barriers != has_guards:
        raise ValueError(f"{path}: barriers and guards need each other, only found {'barriers' if has_barriers else 'guards'}")
    return LevelData((columns * TILE_SIZE, rows * TILE_SIZE), spawns[0], endings[0], npc_spawns, merge_tiles(tiles))


def merge_tiles(tiles: dict[tuple[int, int], TileKind]) -> list[WorldObject]:
    """Join equal neighbours into as few objects as possible, rows first so floors stay intact"""
    objects = []
    pending = dict(tiles)
    for column, row in sorted(tiles, key=lambda tile: (tile[1], tile[0])): # sort by row first, then column
        if (column, row) not in pending: # already merged into a previous object
            continue
        kind = pending[column, row]
        width = _run_length(pending, kind, column, row)
        height = 1
        # Only take the row below if its run is exactly as wide
        while ( pending.get((column - 1, row + height)) != kind
            and _run_length(pending, kind, column, row + height) == width):
            height += 1
        # Remove all the tiles that are now part of this object from the pending list
        for y in range(row, row + height):
            for x in range(column, column + width):
                del pending[x, y]
        object_type, surface = kind
        rect = Rect(column * TILE_SIZE, row * TILE_SIZE, width * TILE_SIZE, height * TILE_SIZE)
        objects.append(object_type(rect, surface))
    return objects


def _run_length(tiles, kind, column, row):
    length = 0
    while tiles.get((column + length, row)) == kind:
        length += 1
    return length
