from constants import (
    ANIMATION_ATTACK,
    ANIMATION_DEAD,
    ANIMATION_FALL,
    ANIMATION_HURT,
    ANIMATION_IDLE,
    ANIMATION_JUMP,
    ANIMATION_WALK,
)
from entities.melee.settings import MELEE_ATTACK_ACTIVE, MELEE_ATTACK_RECOVERY, MELEE_ATTACK_STARTUP
from entities.player.constants import ANIMATION_SHOOT, ANIMATION_WIN
from settings import ASSETS_DIR
from system.graphics.animation import AnimationClip, PhasedClip

# Distances in pixels; speeds in pixels/second
PLAYER_SIZE = (32, 48)
PLAYER_SPEED = 250.0
JUMP_SPEED = 800.0
COYOTE_TIME = 0.08  # seconds of grace after leaving a platform to still jump
JUMP_BUFFER_TIME = 0.08  # seconds a jump pressed before landing is remembered
PLAYER_MAX_HEALTH = 5
PLAYER_INVULNERABILITY_TIME = 1.0  # seconds without damage after being hit
PLAYER_GAME_OVER_DELAY = 1.5  # seconds between dying and the game over screen
PLAYER_WIN_DELAY = 1.2  # seconds between reaching the ending and the win screen
PLAYER_SPECTATE_DELAY = 1.2  # seconds the camera stays on a player who died or escaped, before the other
PLAYER_FALL_DAMAGE = 1  # taken when falling off the level
PLAYER_KNOCKBACK_TIME = 0.2  # seconds movement input is ignored after a knockback
PLAYER_COLORS = [(228, 59, 68), (0, 92, 168)]  # bandana and health of each player, red then blue
PLAYER_COLOR = PLAYER_COLORS[0]

# Animations: one horizontal strip per animation in PLAYER_SPRITE_DIR, art facing right.
# Neutral grays take the player's color, keep them for the bandana.
PLAYER_SPRITE_DIR = ASSETS_DIR / "sprites" / "hazel"
PLAYER_SPRITE_ANCHOR = (40, 64)  # point of the frame on the middle of the feet
PLAYER_SHOOT_POSE_TIME = 0.25
PLAYER_HURT_POSE_TIME = 0.2
PLAYER_ANIMATIONS = {
    ANIMATION_IDLE: AnimationClip(frames=8, frame_time=0.12),
    ANIMATION_WALK: AnimationClip(frames=8, frame_time=0.06),
    ANIMATION_JUMP: AnimationClip(frames=3, frame_time=0.10, loop=False),
    ANIMATION_FALL: AnimationClip(frames=4, frame_time=0.08),
    # Frames of each attack phase, in step with the melee hitbox
    ANIMATION_ATTACK: PhasedClip(((2, MELEE_ATTACK_STARTUP), (4, MELEE_ATTACK_ACTIVE), (2, MELEE_ATTACK_RECOVERY))),
    ANIMATION_SHOOT: AnimationClip(frames=2, frame_time=0.08, loop=False),
    ANIMATION_HURT: AnimationClip(frames=2, frame_time=PLAYER_HURT_POSE_TIME / 2, loop=False),
    ANIMATION_DEAD: AnimationClip(frames=8, frame_time=0.11, loop=False),
    ANIMATION_WIN: AnimationClip(frames=2, frame_time=0.35, loop=False),
}
