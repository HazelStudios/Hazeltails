# Distances in pixels; speeds in pixels/second
PLAYER_SIZE = (32, 48)
PLAYER_SPEED = 250.0
JUMP_SPEED = 800.0
COYOTE_TIME = 0.08  # seconds of grace after leaving a platform to still jump
JUMP_BUFFER_TIME = 0.08  # seconds a jump pressed before landing is remembered
PLAYER_MAX_HEALTH = 5
PLAYER_INVULNERABILITY_TIME = 1.0  # seconds without damage after being hit
PLAYER_RESPAWN_DELAY = 1.5  # seconds between dying and the level restarting
PLAYER_KNOCKBACK_TIME = 0.2  # seconds movement input is ignored after a knockback
PLAYER_KNOCKBACK_COOLDOWN = 0.3  # seconds after that knockback is over before the next one
PLAYER_COLOR = (225, 157, 88)
PLAYER_MAX_AMMO = 8

# HUD health bar
PLAYER_HEALTH_BAR_SIZE = (200, 14)
PLAYER_HEALTH_BAR_POSITION = (16, 42)
PLAYER_AMMO_TEXT_POSITION = (228, 38)
