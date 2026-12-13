from dataclasses import dataclass
from pathlib import Path
from world.settings import DAY_SKY_COLOR, LEVELS_DIR, NIGHT_SKY_COLOR


@dataclass(frozen=True)
class LevelEntry:
    name: str
    path: Path
    sky_color: tuple[int, int, int]


LEVELS = [
    LevelEntry("Level 1", LEVELS_DIR / "level_1.png", DAY_SKY_COLOR),
    LevelEntry("Level 2", LEVELS_DIR / "level_2.png", NIGHT_SKY_COLOR),
]
