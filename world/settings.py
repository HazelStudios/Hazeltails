from settings import DATA_DIR

BACKGROUND_COLOR = (26, 32, 44)

LEVELS_DIR = DATA_DIR / "levels"
FIRST_LEVEL = LEVELS_DIR / "level_1.png"
TILE_SIZE = 32  # world pixels for each pixel of a level bitmap

# How each surface looks, replace the colors with sprites later
SURFACE_COLORS = {
    "grass": (62, 137, 72),
    "stone": (90, 105, 136),
    "leaves": (38, 92, 66),
}

# Level bitmap legend: the color of a pixel decides what goes in its tile.
# Transparent pixels are empty too.
EMPTY_TILE = (255, 255, 255)
GROUND_TILES = {
    (0, 128, 0): "grass",
    (128, 128, 128): "stone",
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
