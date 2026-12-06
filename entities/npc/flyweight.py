import logging
from dataclasses import dataclass

from entities.melee.melee_stats import MeleeStats
from entities.npc.behaviors import NPC_BEHAVIORS, NPCBehavior
from entities.npc.settings import (
    NPC_ATTACK_DECISION_SIZE,
    NPC_ATTACK_MIN_GAP,
    NPC_INVESTIGATE_DISTANCE,
    NPC_JUMP_SPEED,
    NPC_LOOK_TIME,
    NPC_MEMORY_TIME,
    NPC_REPATH_INTERVAL,
    NPC_RETURN_TIMEOUT,
    NPC_SEARCH_RANGE,
    NPC_SPEED,
    NPC_TRIP_TIMEOUT,
    NPC_WANDER_PAUSE,
    NPC_WANDER_RANGE,
    NPC_WANDER_SPEED,
)
from entities.projectile.flyweight import ProjectileFlyweight, ProjectileFlyweightFactory

logger = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class NPCFlyweight:
    """Everything that defines an NPC type, shared by every NPC of that type"""
    behavior: NPCBehavior
    size: tuple[int, int]
    color: tuple[int, int, int]
    max_health: float
    respawn_delay: float
    vision_size: tuple[int, int]
    melee: MeleeStats | None = None
    projectile: ProjectileFlyweight | None = None
    fixed_facing: bool = False # never turns, not even when hit from behind
    shot_startup: float = 0.0 # seconds between seeing the target and firing
    shot_recovery: float = 0.0 # seconds after the shot until it can act again
    speed: float = NPC_SPEED
    jump_speed: float = NPC_JUMP_SPEED
    search_range: float = NPC_SEARCH_RANGE
    repath_interval: float = NPC_REPATH_INTERVAL
    memory_time: float = NPC_MEMORY_TIME
    wander_speed: float = NPC_WANDER_SPEED
    wander_range: float = NPC_WANDER_RANGE
    wander_pause: tuple[float, float] = NPC_WANDER_PAUSE
    trip_timeout: float = NPC_TRIP_TIMEOUT
    return_timeout: float = NPC_RETURN_TIMEOUT
    investigate_distance: float = NPC_INVESTIGATE_DISTANCE
    look_time: float = NPC_LOOK_TIME
    attack_min_gap: float = NPC_ATTACK_MIN_GAP
    attack_decision_size: tuple[int, int] = NPC_ATTACK_DECISION_SIZE

    @classmethod
    def from_dict(cls, data: dict) -> "NPCFlyweight":
        """Build from a settings dict, missing or unknown keys fail here instead of mid-game"""
        fields = dict(data)
        name = fields["behavior"]
        if name not in NPC_BEHAVIORS:
            raise ValueError(f"Unknown NPC behavior '{name}', expected one of {sorted(NPC_BEHAVIORS)}")
        fields["behavior"] = NPC_BEHAVIORS[name]
        if "melee" in fields:
            fields["melee"] = MeleeStats(**fields["melee"])
        if "projectile" in fields:
            fields["projectile"] = ProjectileFlyweightFactory().get_flyweight(fields["projectile"])
        return cls(**fields)


class NPCFlyweightFactory:

    def __init__(self, initial_flyweights: list[dict]):
        self._flyweights: dict[str, NPCFlyweight] = {}
        for state in initial_flyweights:
            self._flyweights[self.get_key(state)] = NPCFlyweight.from_dict(state)

    def get_key(self, state: dict):
        return "_".join(f"{k}:{state[k]}" for k in sorted(state.keys()))

    def get_flyweight(self, shared_state: dict):
        key = self.get_key(shared_state)

        if not self._flyweights.get(key):
            logger.debug("NPCFlyweightFactory: Can't find a flyweight, creating new one.")
            self._flyweights[key] = NPCFlyweight.from_dict(shared_state)
        else:
            logger.debug("NPCFlyweightFactory: Reusing existing flyweight.")

        return self._flyweights[key]

    def list_flyweights(self):
        count = len(self._flyweights)
        logger.debug("NPCFlyweightFactory: I have %d flyweights:", count)
        for key in self._flyweights:
            logger.debug(" - %s", key)
