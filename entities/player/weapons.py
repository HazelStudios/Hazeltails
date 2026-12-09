from dataclasses import dataclass

from entities.player.settings import PLAYER_MAX_AMMO
from entities.projectile.settings import (
    PROJECTILE_AMMO_REPLENISH,
    PROJECTILE_COLOR,
    PROJECTILE_COOLDOWN,
    PROJECTILE_DAMAGE,
    PROJECTILE_LIFETIME,
    PROJECTILE_RADIUS,
    PROJECTILE_SPEED,
)


@dataclass(frozen=True)
class WeaponEntry:
    name: str
    available: bool  # unavailable weapons are listed but cannot be picked
    projectile: dict | None = None  # shared state of the ProjectileFlyweight
    max_ammo: int = 0


PLAYER_WEAPONS = [
    WeaponEntry(
        "Hazelnut shooter",
        True,
        {
            "radius": PROJECTILE_RADIUS,
            "speed": PROJECTILE_SPEED,
            "lifetime": PROJECTILE_LIFETIME,
            "cooldown": PROJECTILE_COOLDOWN,
            "color": PROJECTILE_COLOR,
            "damage": PROJECTILE_DAMAGE,
            "ammo_replenish": PROJECTILE_AMMO_REPLENISH,
        },
        PLAYER_MAX_AMMO,
    ),
    WeaponEntry("Weapon 2 (todo)", False),
]
