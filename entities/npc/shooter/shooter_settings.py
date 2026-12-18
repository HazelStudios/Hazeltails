from constants import (
    ANIMATION_ATTACK,
    ANIMATION_DEAD,
    ANIMATION_HURT,
    ANIMATION_IDLE,
    SOUND_SHOOTER_ATTACK,
    SOUND_SHOOTER_DEATH,
    SOUND_SHOOTER_HURT,
)
from entities.npc.settings import NPC_CONTACT_DAMAGE, NPC_HURT_POSE_TIME, NPC_KNOCKBACK
from entities.projectile.settings import PINECONE
from settings import ASSETS_DIR
from system.graphics.animation import AnimationClip, PhasedClip

NPC_SHOOTER_SIZE = (48, 72)
NPC_SHOOTER_COLOR = (92, 128, 214)
NPC_SHOOTER_MAX_HEALTH = 10
NPC_SHOOTER_VISION_SIZE = (450, 40)
NPC_SHOOTER_SHOT_STARTUP = 0.6
NPC_SHOOTER_SHOT_RECOVERY = 0.7
NPC_SHOOTER_SHOT_COOLDOWN = 0.7
NPC_SHOOTER_SHOT_DAMAGE = 1
NPC_SHOOTER_MUZZLE = (-2, 31)

# Animations: one horizontal strip per animation in the sprite directory, art facing right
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
