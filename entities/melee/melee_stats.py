from dataclasses import dataclass

@dataclass(frozen=True)
class MeleeStats:
    range: float     # hitbox width in front of the owner
    size: float      # hitbox height
    startup: float   # seconds before the hitbox becomes active
    active: float    # seconds the hitbox can hit
    recovery: float  # seconds after the hitbox until the attack ends
    cooldown: float
    damage: float
    knockback_speed: float
    knockback_time: float
    offset: tuple[int, int]  # offset of the hitbox from the owner (x, y)