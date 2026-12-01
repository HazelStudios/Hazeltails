import logging
from constants import (
    ACTION_ATTACK,
    ACTION_DIE,
    ACTION_INVESTIGATE,
    ACTION_RETURN,
    ACTION_SEARCH,
    ACTION_WANDER,
)
from entities.npc.npc_states import (
    NPCAttackState,
    NPCDeadState,
    NPCInvestigateState,
    NPCReturnState,
    NPCSearchState,
    NPCWanderState,
)

logger = logging.getLogger(__name__)


class NPCFlyweight:

    def __init__(self, shared_state: dict):
        self._shared_state = shared_state
        self.size: tuple[int, int] = shared_state["size"]
        self.speed: float = shared_state["speed"]
        self.jump_speed: float = shared_state["jump_speed"]
        self.search_range: float = shared_state["search_range"]
        self.color: tuple[int, int, int] = shared_state["color"]
        self.max_health: float = shared_state["max_health"]
        self.respawn_delay: float = shared_state["respawn_delay"]
        self.vision_size: tuple[int, int] = shared_state["vision_size"]
        self.memory_time: float = shared_state["memory_time"]
        self.wander_speed: float = shared_state["wander_speed"]
        self.wander_range: float = shared_state["wander_range"]
        self.wander_pause: tuple[float, float] = shared_state["wander_pause"]
        self.trip_timeout: float = shared_state["trip_timeout"]
        self.return_timeout: float = shared_state["return_timeout"]
        self.investigate_distance: float = shared_state["investigate_distance"]
        self.look_time: float = shared_state["look_time"]
        self.attack_min_gap: float = shared_state["attack_min_gap"]
        self.attack_decision_size: tuple[int, int] = shared_state["attack_decision_size"]

        self.wander_state = NPCWanderState()
        self.search_state = NPCSearchState()
        self.attack_state = NPCAttackState()
        self.investigate_state = NPCInvestigateState()
        self.return_state = NPCReturnState()
        self.dead_state = NPCDeadState()

        self.transitions = {
            (self.wander_state, ACTION_SEARCH): self.search_state,
            (self.wander_state, ACTION_INVESTIGATE): self.investigate_state,
            (self.wander_state, ACTION_DIE): self.dead_state,
            (self.search_state, ACTION_RETURN): self.return_state,
            (self.search_state, ACTION_WANDER): self.wander_state,
            (self.search_state, ACTION_ATTACK): self.attack_state,
            (self.search_state, ACTION_DIE): self.dead_state,
            (self.attack_state, ACTION_SEARCH): self.search_state,
            (self.attack_state, ACTION_WANDER): self.wander_state,
            (self.attack_state, ACTION_DIE): self.dead_state,
            (self.investigate_state, ACTION_SEARCH): self.search_state,
            (self.investigate_state, ACTION_RETURN): self.return_state,
            (self.investigate_state, ACTION_WANDER): self.wander_state,
            (self.investigate_state, ACTION_DIE): self.dead_state,
            (self.return_state, ACTION_SEARCH): self.search_state,
            (self.return_state, ACTION_INVESTIGATE): self.investigate_state,
            (self.return_state, ACTION_WANDER): self.wander_state,
            (self.return_state, ACTION_DIE): self.dead_state,
            (self.dead_state, ACTION_WANDER): self.wander_state,
        }


class NPCFlyweightFactory:

    def __init__(self, initial_flyweights: list[dict]):
        self._flyweights: dict[str, NPCFlyweight] = {}
        for state in initial_flyweights:
            self._flyweights[self.get_key(state)] = NPCFlyweight(state)

    def get_key(self, state: dict):
        return "_".join(f"{k}:{state[k]}" for k in sorted(state.keys()))

    def get_flyweight(self, shared_state: dict):
        key = self.get_key(shared_state)

        if not self._flyweights.get(key):
            logger.debug("NPCFlyweightFactory: Can't find a flyweight, creating new one.")
            self._flyweights[key] = NPCFlyweight(shared_state)
        else:
            logger.debug("NPCFlyweightFactory: Reusing existing flyweight.")

        return self._flyweights[key]

    def list_flyweights(self):
        count = len(self._flyweights)
        logger.debug("NPCFlyweightFactory: I have %d flyweights:", count)
        for key in self._flyweights:
            logger.debug(" - %s", key)
