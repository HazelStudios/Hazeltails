from settings import ASSETS_DIR, DATA_DIR

# remove the sky colors when every level has a background
DAY_SKY_COLOR = (139, 190, 214)
NIGHT_SKY_COLOR = (26, 32, 44)

LEVELS_DIR = DATA_DIR / "levels"
BACKGROUNDS_DIR = ASSETS_DIR / "backgrounds"
TILE_SIZE = 32  # world pixels for each pixel of a level bitmap

TERRAIN_SPRITE_DIR = ASSETS_DIR / "sprites" / "world"
TERRAIN_PATTERN_TILES = 4  # the pattern repeats after this many tiles
TERRAIN_CUT_COLOR = (255, 0, 255)  # pixels of this color are see-through
ENDING_SPRITE_PATH = TERRAIN_SPRITE_DIR / "chestnuts.png"
BARRIER_SPRITE_PATH = TERRAIN_SPRITE_DIR / "planks.png"

# Level bitmap legend: the color of a pixel decides what goes in its tile.
# Transparent pixels are empty too.
EMPTY_TILE = (255, 255, 255)
GROUND_TILES = {
    (0, 128, 0): "grass",
    (160, 160, 160): "stone",
}
PLATFORM_TILES = {
    (128, 64, 0): "leaves",
}
PLAYER_SPAWN_TILE = (0, 0, 255)
NPC_SPAWN_TILES = {  # kind and the side it faces
    (255, 0, 0): ("stalker", 1),
    (128, 0, 0): ("stalker", -1),
    (255, 0, 255): ("shooter", 1),
    (128, 0, 128): ("shooter", -1),
}
GUARD_SPAWN_TILES = {  # the same NPCs in a lighter color, the barriers open when all of them are defeated
    (255, 128, 128): ("stalker", 1),
    (128, 64, 64): ("stalker", -1),
    (255, 128, 255): ("shooter", 1),
    (128, 64, 128): ("shooter", -1),
}
BARRIER_TILE = (255, 128, 0)
ENDING_TILE = (255, 255, 0)
