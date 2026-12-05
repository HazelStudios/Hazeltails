from pathlib import Path
import pygame
from constants import ACTION_JUMP

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

TITLE = "Hazeltails"
WINDOW_SIZE = (960, 540)
TARGET_FPS = 60
FIXED_DT = 1.0 / 120.0
MAX_FRAME_TIME = 0.1

# Distances in pixels; speeds in pixels/second; gravity in pixels/second
PLAYER_SIZE = (32, 48)
PLAYER_SPEED = 250.0
JUMP_SPEED = 800.0
GRAVITY = 1800.0
MAX_FALL_SPEED = 900.0
COYOTE_TIME = 0.08  # seconds of grace after leaving a platform to still jump
JUMP_BUFFER_TIME = 0.08  # seconds a jump pressed before landing is remembered
PLAYER_MAX_HEALTH = 7
PLAYER_INVULNERABILITY_TIME = 1.0  # seconds without damage after being hit
PLAYER_RESPAWN_DELAY = 1.5  # seconds between dying and the level restarting
PLAYER_MAX_AMMO = 10

# NPC Flyweight & Pathfinding settings
NPC_SIZE = (32, 48)
NPC_SPEED = 210.0
NPC_JUMP_SPEED = 800.0
NPC_SEARCH_RANGE = 3000.0
NPC_WAYPOINT_STEP = 64
NPC_REPATH_INTERVAL = 0.25
NPC_MAX_HEALTH = 25
NPC_RESPAWN_DELAY = 3.0  # seconds between dying and coming back at the spawn
NPC_VISION_SIZE = (350, 250)  # box in front of the NPC where it notices the player
NPC_VISION_COLOR = (255, 220, 120)
NPC_MEMORY_TIME = 1.0  # seconds it keeps chasing after losing sight
NPC_WANDER_SPEED = 130.0
NPC_WANDER_RANGE = 200.0 # width of the area it paces around the spot where it settled
NPC_WANDER_PAUSE = (0.4, 1.2) # shortest and longest rest before walking back
NPC_TRIP_TIMEOUT = 8.0 # seconds it keeps trying to reach a spot while after the player
NPC_RETURN_TIMEOUT = 15.0 # seconds it has to walk back to its spawn
NPC_INVESTIGATE_DISTANCE = 300.0  # how far it goes towards where a hit came from
NPC_LOOK_TIME = 1.5  # seconds it keeps looking once it gets there

# NPC melee attack settings
NPC_ATTACK_RANGE = 60.0
NPC_ATTACK_SIZE = 75.0
NPC_ATTACK_OFFSET = (5, -5)
NPC_ATTACK_COOLDOWN = 1.0
NPC_ATTACK_STARTUP = 0.60  # slower than the player's, time to dodge or hit first
NPC_ATTACK_ACTIVE = 0.20
NPC_ATTACK_RECOVERY = 0.25
NPC_ATTACK_DAMAGE = 1
NPC_ATTACK_MIN_GAP = 2  # space to the target below which it steps back
NPC_ATTACK_DECISION_SIZE = (35, 42)
NPC_ATTACK_DECISION_COLOR = (255, 130, 40)

# Projectile settings
PROJECTILE_RADIUS = 6
PROJECTILE_SPEED = 600.0
PROJECTILE_LIFETIME = 1.5
PROJECTILE_COOLDOWN = 0.60
PROJECTILE_COLOR = (255, 220, 40)
PROJECTILE_POOL_SIZE = 16
PROJECTILE_DAMAGE = 5
PROJECTILE_AMMO_REPLENISH = 3  # shots given back for each melee hit landed

# Melee Attack settings
MELEE_ATTACK_RANGE = 25.0
MELEE_ATTACK_SIZE = 40.0
MELEE_ATTACK_OFFSET = (5, -5)
MELEE_ATTACK_COOLDOWN = 0.75
MELEE_ATTACK_STARTUP = 0.20
MELEE_ATTACK_ACTIVE = 0.15
MELEE_ATTACK_RECOVERY = 0.10
MELEE_ATTACK_COLOR = (255, 0, 255)
MELEE_ATTACK_DAMAGE = 3

# Collision settings
COLLISION_CELL_SIZE = 128
HIT_FLASH_DURATION = 0.1
HIT_FLASH_COLOR = (255, 255, 255, 128)

# Health bar and HUD settings
NPC_HEALTH_BAR_SIZE = (40, 6)
NPC_HEALTH_BAR_GAP = 6  # space between the bar and the top of the NPC
PLAYER_HEALTH_BAR_SIZE = (200, 14)
PLAYER_HEALTH_BAR_POSITION = (16, 42)
PLAYER_AMMO_TEXT_POSITION = (228, 38)
PAUSE_TEXT_POSITION = (16, 68)
HEALTH_BAR_COLOR = (88, 204, 110)
HEALTH_BAR_BACKGROUND_COLOR = (110, 35, 40)
HEALTH_BAR_BORDER_COLOR = (235, 235, 235)

BACKGROUND_COLOR = (26, 32, 44)
PLATFORM_COLOR = (82, 125, 90)
PLAYER_COLOR = (225, 157, 88)
NPC_COLOR = (214, 93, 108)
TEXT_COLOR = (235, 235, 235)

NPC_STALKER = {
    "behavior": "stalker",  # key in entities.npc.behaviors.NPC_BEHAVIORS
    "melee": {
        "range": NPC_ATTACK_RANGE,
        "size": NPC_ATTACK_SIZE,
        "startup": NPC_ATTACK_STARTUP,
        "active": NPC_ATTACK_ACTIVE,
        "recovery": NPC_ATTACK_RECOVERY,
        "cooldown": NPC_ATTACK_COOLDOWN,
        "offset": NPC_ATTACK_OFFSET,
        "damage": NPC_ATTACK_DAMAGE,
    },
    "size": NPC_SIZE,
    "speed": NPC_SPEED,
    "jump_speed": NPC_JUMP_SPEED,
    "search_range": NPC_SEARCH_RANGE,
    "repath_interval": NPC_REPATH_INTERVAL,
    "color": NPC_COLOR,
    "max_health": NPC_MAX_HEALTH,
    "respawn_delay": NPC_RESPAWN_DELAY,
    "vision_size": NPC_VISION_SIZE,
    "memory_time": NPC_MEMORY_TIME,
    "wander_speed": NPC_WANDER_SPEED,
    "wander_range": NPC_WANDER_RANGE,
    "wander_pause": NPC_WANDER_PAUSE,
    "trip_timeout": NPC_TRIP_TIMEOUT,
    "return_timeout": NPC_RETURN_TIMEOUT,
    "investigate_distance": NPC_INVESTIGATE_DISTANCE,
    "look_time": NPC_LOOK_TIME,
    "attack_min_gap": NPC_ATTACK_MIN_GAP,
    "attack_decision_size": NPC_ATTACK_DECISION_SIZE,
}

# Navigation graph tuning
NAV_MAX_REACH_X = 320.0
NAV_MAX_DROP_X = 200.0
NAV_LEVEL_TOLERANCE_Y = 16
NAV_FALL_PAST_TARGET_TOLERANCE = 16.0
NAV_MAX_FLIGHT_TIME = 2.5
NAV_LANDING_TOLERANCE_FACTOR = 0.75

# Path following tolerances
NPC_WAYPOINT_TOLERANCE_X = 12
NPC_EDGE_WAYPOINT_TOLERANCE_X = 5
NPC_WAYPOINT_TOLERANCE_Y = 18
NPC_LAUNCH_TOLERANCE_X = 16

KEY_BINDINGS = {
    "move_left": [pygame.K_a, pygame.K_LEFT],
    "move_right": [pygame.K_d, pygame.K_RIGHT],
    ACTION_JUMP: [pygame.K_SPACE],
    "toggle_vision": [pygame.K_m],
    "shoot": [pygame.K_k],
    "melee_attack": [pygame.K_l],
    "pause": [pygame.K_p],
    "restart": [pygame.K_r],
    "quit": [pygame.K_ESCAPE],
}
