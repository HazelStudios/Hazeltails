"""Flyweight pattern: the data that every NPC of a kind shares, with the factory that creates it once"""
import logging
from dataclasses import dataclass

from entities.melee.melee_stats import MeleeStats
from entities.npc.behaviors import NPC_BEHAVIORS, NPCBehavior
from entities.npc.stats import MovementStats, RangedStats, SpriteStats
from entities.projectile.flyweight import ProjectileFlyweightFactory

logger = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class NPCFlyweight:
    """Everything that defines an NPC type, shared by every NPC of that type"""
    behavior: NPCBehavior
    size: tuple[int, int]
    color: tuple[int, int, int]
    max_health: float
    vision_size: tuple[int, int]
    hurt_sound: str
    death_sound: str
    fixed_facing: bool = False  # never turns, not even when hit from behind
    contact_damage: float = 0  # 0: touching it does not hurt
    knockback: tuple[float, float] | None = None  # push and hop speed of a contact hit
    melee: MeleeStats | None = None
    movement: MovementStats | None = None
    ranged: RangedStats | None = None
    sprites: SpriteStats | None = None  # None: drawn as a rectangle

    @classmethod
    def from_dict(cls, data: dict) -> "NPCFlyweight":
        """Build from a settings dict, missing or unknown keys fail here instead of mid-game"""
        fields = dict(data)
        name = fields["behavior"]
        if name not in NPC_BEHAVIORS:
            raise ValueError(f"Unknown NPC behavior '{name}', expected one of {sorted(NPC_BEHAVIORS)}")
        behavior = NPC_BEHAVIORS[name]
        missing = sorted(behavior.requires - fields.keys())
        if missing:
            raise ValueError(f"NPC behavior '{name}' requires {missing} in its settings")
        if fields.get("knockback") is not None and not fields.get("contact_damage"):
            raise ValueError(f"NPC behavior '{name}' has knockback, which requires a contact_damage above 0")
        fields["behavior"] = behavior
        if "melee" in fields:
            fields["melee"] = MeleeStats(**fields["melee"])
        if "movement" in fields:
            fields["movement"] = MovementStats(**fields["movement"])
        if "ranged" in fields:
            ranged = dict(fields["ranged"])
            ranged["projectile"] = ProjectileFlyweightFactory().get_flyweight(ranged["projectile"])
            fields["ranged"] = RangedStats(**ranged)
        if "sprites" in fields:
            fields["sprites"] = SpriteStats(**fields["sprites"])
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
