from settings import ASSETS_DIR
from system.animation import AnimationClip

PROJECTILE_RADIUS = 6
PROJECTILE_SPEED = 600.0
PROJECTILE_LIFETIME = 1.5
PROJECTILE_COOLDOWN = 0.60
PROJECTILE_COLOR = (255, 220, 40)
PROJECTILE_POOL_SIZE = 16
PROJECTILE_DAMAGE = 4
PROJECTILE_AMMO_REPLENISH = 2  # shots given back for each melee hit landed
PROJECTILE_SPRITE = "hazelnut"

PROJECTILE_SPRITE_DIR = ASSETS_DIR / "sprites" / "projectiles"
PROJECTILE_SPRITE_ANCHOR = (6, 6)  # center of the frame
PROJECTILE_ANIMATIONS = {
    PROJECTILE_SPRITE: AnimationClip(frames=4, frame_time=0.06),
}
