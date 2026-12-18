from dataclasses import dataclass
from entities.projectile.flyweight import ProjectileFlyweight
from pathlib import Path
from system.graphics.animation import AnimationClip, PhasedClip

@dataclass(frozen=True)
class MovementStats:
    speed: float
    jump_speed: float
    search_range: float
    repath_interval: float
    memory_time: float # seconds it keeps chasing after losing sight
    wander_speed: float
    wander_range: float # width of the area it paces around the spot where it settled
    wander_pause: tuple[float, float] # shortest and longest rest before walking back
    trip_timeout: float # seconds it keeps trying to reach a spot
    return_timeout: float # seconds it has to walk back to its spawn
    investigate_distance: float # how far it goes towards where a hit came from
    look_time: float # seconds it keeps looking once it gets there
    attack_min_gap: float # space to the target below which it steps back
    attack_decision_size: tuple[int, int]

@dataclass(frozen=True)
class RangedStats:
    projectile: ProjectileFlyweight
    startup: float # seconds between seeing the target and firing
    recovery: float # seconds after the shot until it can act again
    muzzle: tuple[int, int] # where the shot leaves, forward and up from the middle of the feet
    sound: str

@dataclass(frozen=True)
class SpriteStats:
    directory: Path # one strip per clip, art facing right
    clips: dict[str, AnimationClip | PhasedClip]
    anchor: tuple[int, int] # point of the frame on the middle of the feet
