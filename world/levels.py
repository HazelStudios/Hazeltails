from dataclasses import dataclass
from pathlib import Path
from world.settings import LEVELS_DIR


@dataclass(frozen=True)
class LevelEntry:
    name: str
    path: Path


LEVELS = [
    LevelEntry("Level 1", LEVELS_DIR / "level_1.png"),
    LevelEntry("Level 2", LEVELS_DIR / "level_2.png"),
]
