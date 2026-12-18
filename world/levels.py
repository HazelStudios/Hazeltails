from dataclasses import dataclass
from pathlib import Path

from system.settings import MUSIC_DIR
from world.settings import BACKGROUNDS_DIR, LEVELS_DIR


@dataclass(frozen=True)
class LevelEntry:
    name: str
    path: Path
    background: Path
    music: Path


LEVELS = [
    LevelEntry("Level 1", LEVELS_DIR / "level_1.png", BACKGROUNDS_DIR / "level_1.png", MUSIC_DIR / "level_1.ogg"),
    LevelEntry("Level 2", LEVELS_DIR / "level_2.png", BACKGROUNDS_DIR / "level_2.png", MUSIC_DIR / "level_2.ogg"),
    LevelEntry("Level 3", LEVELS_DIR / "level_3.png", BACKGROUNDS_DIR / "level_3.png", MUSIC_DIR / "level_3.ogg"),
]
