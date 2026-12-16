from dataclasses import dataclass
from pathlib import Path
from world.settings import BACKGROUNDS_DIR, DAY_SKY_COLOR, LEVELS_DIR, NIGHT_SKY_COLOR


@dataclass(frozen=True)
class LevelEntry:
    name: str
    path: Path
    sky_color: tuple[int, int, int]  # remove when every level has a background
    background: Path | None = None  # make it required then


LEVELS = [
    LevelEntry("Level 1", LEVELS_DIR / "level_1.png", DAY_SKY_COLOR),
    LevelEntry("Level 2", LEVELS_DIR / "level_2.png", NIGHT_SKY_COLOR, BACKGROUNDS_DIR / "level_2.png"),
    LevelEntry("Level 3", LEVELS_DIR / "level_3.png", NIGHT_SKY_COLOR, BACKGROUNDS_DIR / "level_3.png"),
]
