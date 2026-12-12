from dataclasses import dataclass, field
from pathlib import Path

from entities.player.settings import PLAYER_MAX_AMMO
from entities.projectile.settings import (
    PROJECTILE_AMMO_REPLENISH,
    PROJECTILE_COLOR,
    PROJECTILE_COOLDOWN,
    PROJECTILE_DAMAGE,
    PROJECTILE_LIFETIME,
    PROJECTILE_RADIUS,
    PROJECTILE_SPEED,
    PROJECTILE_SPRITE,
)
from settings import ASSETS_DIR


@dataclass(frozen=True)
class WeaponEntry:
    name: str
    available: bool  # unavailable weapons are listed but cannot be picked
    projectile: dict | None = None  # shared state of the ProjectileFlyweight
    max_ammo: int = 0
    icon: Path | None = None


HAZELNUT_PROJECTILE = {
    "radius": PROJECTILE_RADIUS,
    "speed": PROJECTILE_SPEED,
    "lifetime": PROJECTILE_LIFETIME,
    "cooldown": PROJECTILE_COOLDOWN,
    "color": PROJECTILE_COLOR,
    "damage": PROJECTILE_DAMAGE,
    "ammo_replenish": PROJECTILE_AMMO_REPLENISH,
    "sprite": PROJECTILE_SPRITE,
}
HAZELNUT_ICON = ASSETS_DIR / "ui" / "hazelnut.png"

PLAYER_WEAPONS = [
    WeaponEntry("Hazelnut shooter", True, HAZELNUT_PROJECTILE, PLAYER_MAX_AMMO, icon=HAZELNUT_ICON),
    WeaponEntry("Weapon 2", True, HAZELNUT_PROJECTILE, PLAYER_MAX_AMMO, icon=HAZELNUT_ICON),  # placeholder copy
]


def _first_available() -> int:
    return next(index for index, entry in enumerate(PLAYER_WEAPONS) if entry.available)


@dataclass
class Loadout:
    """The weapon chosen on the menus"""
    index: int = field(default_factory=_first_available)

    @property
    def weapon(self) -> WeaponEntry:
        return PLAYER_WEAPONS[self.index]

    def cycle(self) -> None:
        for step in range(1, len(PLAYER_WEAPONS) + 1):
            index = (self.index + step) % len(PLAYER_WEAPONS)
            if PLAYER_WEAPONS[index].available:
                self.index = index
                return
