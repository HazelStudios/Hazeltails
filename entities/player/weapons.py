from dataclasses import dataclass, field
from pathlib import Path

from entities.projectile.settings import HAZELNUT_WEAPON, PINECONE_WEAPON


@dataclass(frozen=True)
class WeaponEntry:
    name: str
    available: bool = True  # unavailable weapons are listed but cannot be picked
    projectile: dict | None = None  # shared state of the ProjectileFlyweight
    max_ammo: int = 0
    icon: Path | None = None


PLAYER_WEAPONS = [WeaponEntry(**HAZELNUT_WEAPON), WeaponEntry(**PINECONE_WEAPON)]


def _first_available() -> int:
    return next(index for index, entry in enumerate(PLAYER_WEAPONS) if entry.available)


@dataclass
class Loadout:
    """The weapon chosen on the menus"""
    index: int = field(default_factory=_first_available)

    @property
    def weapon(self) -> WeaponEntry:
        return PLAYER_WEAPONS[self.index]

    def cycle(self, direction: int = 1) -> None:
        for step in range(1, len(PLAYER_WEAPONS) + 1):
            index = (self.index + direction * step) % len(PLAYER_WEAPONS)
            if PLAYER_WEAPONS[index].available:
                self.index = index
                return
