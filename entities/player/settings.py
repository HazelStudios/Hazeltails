from constants import ANIMATION_ATTACK, ANIMATION_DEAD, ANIMATION_IDLE, ANIMATION_WALK
from entities.player.constants import ANIMATION_FALL, ANIMATION_HURT, ANIMATION_JUMP, ANIMATION_SHOOT
from settings import ASSETS_DIR

# Distances in pixels; speeds in pixels/second
PLAYER_SIZE = (32, 48)
PLAYER_SPEED = 250.0
JUMP_SPEED = 800.0
COYOTE_TIME = 0.08  # seconds of grace after leaving a platform to still jump
JUMP_BUFFER_TIME = 0.08  # seconds a jump pressed before landing is remembered
PLAYER_MAX_HEALTH = 5
PLAYER_INVULNERABILITY_TIME = 1.0  # seconds without damage after being hit
PLAYER_GAME_OVER_DELAY = 1.5  # seconds between dying and the game over screen
PLAYER_FALL_DAMAGE = 1  # taken when falling off the level
PLAYER_KNOCKBACK_TIME = 0.2  # seconds movement input is ignored after a knockback
PLAYER_MAX_AMMO = 8
PLAYER_COLOR = (228, 59, 68)  # bandana and health, each player can have its own

# Animations: one horizontal strip per animation in PLAYER_SPRITE_DIR, named <animation>.png, art facing right.
# Neutral gays take the player's color, keep them for the bandana.
# Sizes in art pixels. Optional variants are used when their file is listed here:
# <base>_shoot (e.g. walk_shoot) and <base>_attack (e.g. jump_attack), with the same keys.
PLAYER_SPRITE_DIR = ASSETS_DIR / "sprites" / "hazel"
PLAYER_FRAME_SIZE = (80, 64)  # room for the tail behind and the arm in front
PLAYER_SPRITE_ANCHOR = (40, 64)  # point of the frame on the middle of the feet
PLAYER_SHOOT_POSE_TIME = 0.25
PLAYER_HURT_POSE_TIME = 0.2
PLAYER_ANIMATIONS = {
    ANIMATION_IDLE: {"frames": 8, "frame_time": 0.12},
    ANIMATION_WALK: {"frames": 8, "frame_time": 0.06},
    ANIMATION_JUMP: {"frames": 3, "frame_time": 0.10, "loop": False},
    ANIMATION_FALL: {"frames": 4, "frame_time": 0.08},
    ANIMATION_ATTACK: {"phase_frames": (2, 4, 2), "loop": False, "frame_size": (96, 64)},
    ANIMATION_SHOOT: {"frames": 2, "frame_time": 0.08, "loop": False},
    ANIMATION_HURT: {"frames": 2, "frame_time": PLAYER_HURT_POSE_TIME / 2, "loop": False},
    ANIMATION_DEAD: {"frames": 8, "frame_time": 0.11, "loop": False},
}
