from dataclasses import dataclass
from pathlib import Path
from world.settings import BACKGROUNDS_DIR, LEVELS_DIR


@dataclass(frozen=True)
class LevelEntry:
    name: str
    path: Path
    background: Path


LEVELS = [
    LevelEntry("Level 1", LEVELS_DIR / "level_1.png", BACKGROUNDS_DIR / "level_1.png"),
    LevelEntry("Level 2", LEVELS_DIR / "level_2.png", BACKGROUNDS_DIR / "level_2.png"),
    LevelEntry("Level 3", LEVELS_DIR / "level_3.png", BACKGROUNDS_DIR / "level_3.png"),
]
