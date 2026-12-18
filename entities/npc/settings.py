from constants import (
    ANIMATION_ATTACK,
    ANIMATION_DEAD,
    ANIMATION_FALL,
    ANIMATION_HURT,
    ANIMATION_IDLE,
    ANIMATION_JUMP,
    ANIMATION_WALK,
    SOUND_SHOOTER_ATTACK,
    SOUND_SHOOTER_DEATH,
    SOUND_SHOOTER_HURT,
    SOUND_STALKER_ATTACK,
    SOUND_STALKER_DEATH,
    SOUND_STALKER_HURT,
)
from entities.npc.constants import ANIMATION_RUN
from entities.projectile.settings import PINECONE
from settings import ASSETS_DIR
from system.animation import AnimationClip, PhasedClip

# NPC Flyweight & Pathfinding settings
NPC_SIZE = (32, 48)
NPC_SPEED = 210.0
NPC_JUMP_SPEED = 720.0
NPC_SEARCH_RANGE = 3000.0
NPC_REPATH_INTERVAL = 0.25
NPC_MAX_HEALTH = 15
NPC_VISION_SIZE = (350, 150)  # box in front of the NPC where it notices the player
NPC_VISION_COLOR = (255, 220, 120)
NPC_MEMORY_TIME = 2.0  # seconds it keeps chasing after losing sight
NPC_WANDER_SPEED = 130.0
NPC_WANDER_RANGE = 200.0 # width of the area it paces around the spot where it settled
NPC_WANDER_PAUSE = (0.4, 1.2) # shortest and longest rest before walking back
NPC_TRIP_TIMEOUT = 8.0 # seconds it keeps trying to reach a spot while after the player
NPC_RETURN_TIMEOUT = 15.0 # seconds it has to walk back to its spawn
NPC_INVESTIGATE_DISTANCE = 300.0  # how far it goes towards where a hit came from
NPC_LOOK_TIME = 1.5  # seconds it keeps looking once it gets there
NPC_COLOR = (214, 93, 108)
NPC_CONTACT_DAMAGE = 1
NPC_KNOCKBACK = (300.0, 300.0)  # push and hop speed

# NPC melee attack settings
NPC_ATTACK_RANGE = 55.0
NPC_ATTACK_SIZE = 60.0
NPC_ATTACK_OFFSET = (5, -5)
NPC_ATTACK_COOLDOWN = 1.0
NPC_ATTACK_STARTUP = 0.50  # slower than the player's, time to dodge or hit first
NPC_ATTACK_ACTIVE = 0.20
NPC_ATTACK_RECOVERY = 0.25
NPC_ATTACK_DAMAGE = 1
NPC_ATTACK_MIN_GAP = 2  # space to the target below which it steps back
NPC_ATTACK_DECISION_SIZE = (35, 42)
NPC_ATTACK_DECISION_COLOR = (255, 130, 40)

# Health bar
NPC_HEALTH_BAR_SIZE = (40, 6)
NPC_HEALTH_BAR_GAP = 6  # space between the bar and the top of the NPC

# Path following tolerances
NPC_WAYPOINT_TOLERANCE_X = 12
NPC_WAYPOINT_TOLERANCE_Y = 18
NPC_LAUNCH_TOLERANCE_X = 16

# Animations: one horizontal strip per animation in the sprite directory, art facing right
NPC_HURT_POSE_TIME = 0.2
STALKER_SPRITE_DIR = ASSETS_DIR / "sprites" / "stalker"
STALKER_SPRITE_ANCHOR = (40, 64)  # point of the frame on the middle of the feet
STALKER_ANIMATIONS = {
    ANIMATION_IDLE: AnimationClip(frames=4, frame_time=0.20),
    ANIMATION_WALK: AnimationClip(frames=8, frame_time=0.12),
    ANIMATION_RUN: AnimationClip(frames=8, frame_time=0.075),
    ANIMATION_JUMP: AnimationClip(frames=3, frame_time=0.10, loop=False),
    ANIMATION_FALL: AnimationClip(frames=4, frame_time=0.08),
    # Frames of each attack phase, in step with the melee hitbox
    ANIMATION_ATTACK: PhasedClip(((3, NPC_ATTACK_STARTUP), (2, NPC_ATTACK_ACTIVE), (2, NPC_ATTACK_RECOVERY))),
    ANIMATION_HURT: AnimationClip(frames=2, frame_time=NPC_HURT_POSE_TIME / 2, loop=False),
    ANIMATION_DEAD: AnimationClip(frames=8, frame_time=0.20, loop=False),
}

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
        "sound": SOUND_STALKER_ATTACK,
    },
    "movement": {
        "speed": NPC_SPEED,
        "jump_speed": NPC_JUMP_SPEED,
        "search_range": NPC_SEARCH_RANGE,
        "repath_interval": NPC_REPATH_INTERVAL,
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
    },
    "sprites": {
        "directory": STALKER_SPRITE_DIR,
        "clips": STALKER_ANIMATIONS,
        "anchor": STALKER_SPRITE_ANCHOR,
    },
    "size": NPC_SIZE,
    "color": NPC_COLOR,
    "contact_damage": NPC_CONTACT_DAMAGE,
    "knockback": NPC_KNOCKBACK,
    "max_health": NPC_MAX_HEALTH,
    "vision_size": NPC_VISION_SIZE,
    "hurt_sound": SOUND_STALKER_HURT,
    "death_sound": SOUND_STALKER_DEATH,
}

# Shooter
NPC_SHOOTER_SIZE = (48, 72)
NPC_SHOOTER_COLOR = (92, 128, 214)
NPC_SHOOTER_MAX_HEALTH = 10
NPC_SHOOTER_VISION_SIZE = (450, 40)
NPC_SHOOTER_SHOT_STARTUP = 0.6
NPC_SHOOTER_SHOT_RECOVERY = 0.7
NPC_SHOOTER_SHOT_COOLDOWN = 0.7
NPC_SHOOTER_SHOT_DAMAGE = 1
NPC_SHOOTER_MUZZLE = (-2, 31)

SHOOTER_SPRITE_DIR = ASSETS_DIR / "sprites" / "shooter"
SHOOTER_SPRITE_ANCHOR = (56, 80)  # point of the frame on the middle of the feet
SHOOTER_ANIMATIONS = {
    ANIMATION_IDLE: AnimationClip(frames=4, frame_time=0.30),
    # Frames before and after the shot, which leaves exactly between the two phases
    ANIMATION_ATTACK: PhasedClip(((3, NPC_SHOOTER_SHOT_STARTUP), (4, NPC_SHOOTER_SHOT_RECOVERY))),
    ANIMATION_HURT: AnimationClip(frames=2, frame_time=NPC_HURT_POSE_TIME / 2, loop=False),
    ANIMATION_DEAD: AnimationClip(frames=8, frame_time=0.20, loop=False),
}

NPC_SHOOTER = {
    "behavior": "shooter",
    "ranged": {
        "projectile": {
            **PINECONE,
            "cooldown": NPC_SHOOTER_SHOT_COOLDOWN,
            "damage": NPC_SHOOTER_SHOT_DAMAGE,
        },
        "startup": NPC_SHOOTER_SHOT_STARTUP,
        "recovery": NPC_SHOOTER_SHOT_RECOVERY,
        "muzzle": NPC_SHOOTER_MUZZLE,
        "sound": SOUND_SHOOTER_ATTACK,
    },
    "fixed_facing": True,
    "sprites": {
        "directory": SHOOTER_SPRITE_DIR,
        "clips": SHOOTER_ANIMATIONS,
        "anchor": SHOOTER_SPRITE_ANCHOR,
    },
    "size": NPC_SHOOTER_SIZE,
    "color": NPC_SHOOTER_COLOR,
    "contact_damage": NPC_CONTACT_DAMAGE,
    "knockback": NPC_KNOCKBACK,
    "max_health": NPC_SHOOTER_MAX_HEALTH,
    "vision_size": NPC_SHOOTER_VISION_SIZE,
    "hurt_sound": SOUND_SHOOTER_HURT,
    "death_sound": SOUND_SHOOTER_DEATH,
}

NPC_TYPES = {"stalker": NPC_STALKER, "shooter": NPC_SHOOTER}
