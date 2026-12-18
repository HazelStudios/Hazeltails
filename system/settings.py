from settings import ASSETS_DIR

# Distances in pixels; speeds in pixels/second; gravity in pixels/second
GRAVITY = 1800.0
MAX_FALL_SPEED = 900.0

# Camera settings
CAMERA_CULL_MARGIN = 64  # world pixels around the screen that are still drawn

# Collision settings
COLLISION_CELL_SIZE = 128
COLLISION_QUERY_MARGIN = 2  # around a body's path: rounding and the ground check

# Audio settings
SOUNDS_DIR = ASSETS_DIR / "audio" / "sounds"
MUSIC_DIR = ASSETS_DIR / "audio" / "music"
VOLUME_STEPS = 10  # loudest volume, 0 is silence
SOUND_VOLUME = 6
MUSIC_VOLUME = 4
MENU_MUSIC = MUSIC_DIR / "menu.ogg"
GAME_OVER_MUSIC = MUSIC_DIR / "game_over.ogg"
WIN_MUSIC = MUSIC_DIR / "win.ogg"
MUSIC_PLAYED_ONCE = {GAME_OVER_MUSIC, WIN_MUSIC}  # the others repeat

# Navigation graph tuning
NAV_WAYPOINT_STEP = 64
NAV_EDGE_WAYPOINT_TOLERANCE_X = 5
NAV_STEER_TOLERANCE_X = 3  # closer than this to a waypoint there is no need to move sideways
NAV_MAX_REACH_X = 320.0
NAV_MAX_DROP_X = 200.0
NAV_LEVEL_TOLERANCE_Y = 16
NAV_FALL_PAST_TARGET_TOLERANCE = 16.0
NAV_MAX_FLIGHT_TIME = 2.5
NAV_LANDING_TOLERANCE_FACTOR = 0.75
