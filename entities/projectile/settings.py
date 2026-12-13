from settings import ASSETS_DIR
from system.animation import AnimationClip

PROJECTILE_POOL_SIZE = 16
HAZELNUT = {
    "radius": 6,
    "speed": 600.0,
    "lifetime": 1.5,
    "cooldown": 0.60,
    "damage": 4,
    "ammo_replenish": 2,
    "color": (255, 220, 40),
    "sprite": "hazelnut",
}

PINECONE = {
    "radius": 15,
    "speed": 450.0,
    "lifetime": 2.5,
    "color": (120, 220, 255),
    "sprite": "pinecone",
}

PLAYER_PINECONE = {**PINECONE, "damage": 6, "cooldown": 0.9, "ammo_replenish": 1}

PROJECTILE_SPRITE_DIR = ASSETS_DIR / "sprites" / "projectiles"
PROJECTILE_ANIMATIONS = {
    HAZELNUT["sprite"]: AnimationClip(frames=4, frame_time=0.06),
    PINECONE["sprite"]: AnimationClip(frames=4, frame_time=0.10),
}
