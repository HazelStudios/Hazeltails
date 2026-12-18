from settings import ASSETS_DIR
from system.graphics.animation import AnimationClip

PROJECTILE_POOL_SIZE = 16

# How each projectile flies and looks, whoever fires it
HAZELNUT = {
    "radius": 6,
    "speed": 600.0,
    "lifetime": 1.5,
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

# Weapons of the player
HAZELNUT_WEAPON = {
    "name": "Hazelnut shooter",
    "icon": ASSETS_DIR / "ui" / "hazelnut.png",
    "max_ammo": 6,
    "projectile": {**HAZELNUT, "damage": 4, "cooldown": 0.60, "ammo_replenish": 2},
}
PINECONE_WEAPON = {
    "name": "Pinecone",
    "icon": ASSETS_DIR / "ui" / "pinecone.png",
    "max_ammo": 4,
    "projectile": {**PINECONE, "damage": 6, "cooldown": 0.90, "ammo_replenish": 1},
}

PROJECTILE_SPRITE_DIR = ASSETS_DIR / "sprites" / "projectiles"
PROJECTILE_ANIMATIONS = {
    HAZELNUT["sprite"]: AnimationClip(frames=4, frame_time=0.06),
    PINECONE["sprite"]: AnimationClip(frames=4, frame_time=0.10),
}
