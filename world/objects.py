from dataclasses import dataclass
from typing import ClassVar

from system.physics.geometry import Rect


@dataclass(frozen=True, eq=False)
class WorldObject:
    """Static piece of the level"""
    rect: Rect
    surface: str
    solid: ClassVar[bool] = True


class Ground(WorldObject):
    """Collides from every side"""


class Platform(WorldObject):
    """Only holds bodies that fall on it from above"""
    solid = False


class Barrier(WorldObject):
    """Solid until the guards of the level are defeated"""


@dataclass(frozen=True)
class NPCSpawn:
    kind: str
    position: tuple[int, int]
    facing: int = 1
    guard: bool = False  # has to be defeated to open the barriers

    def __post_init__(self):
        if self.facing not in (1, -1):
            raise ValueError(f"NPC spawn facing must be 1 or -1, got {self.facing}")
