"""State pattern: the states of each kind of NPC and the transitions between them"""
from dataclasses import dataclass

from constants import ACTION_ATTACK, ACTION_DIE
from entities.npc.constants import (
    ACTION_GUARD,
    ACTION_INVESTIGATE,
    ACTION_RETURN,
    ACTION_SEARCH,
    ACTION_WANDER,
)
from entities.npc.npc_states import NPCDeadState
from entities.npc.shooter.shooter_states import NPCGuardState, NPCShootState
from entities.npc.stalker.stalker_states import (
    NPCAttackState,
    NPCInvestigateState,
    NPCReturnState,
    NPCSearchState,
    NPCWanderState,
)
from system.patterns.fsm import State


@dataclass(frozen=True)
class NPCBehavior:
    """States and transitions of an NPC kind, shared by every NPC that uses it"""
    initial: State  # where it starts
    transitions: dict[tuple[State, str], State]
    requires: frozenset[str] # settings keys the behavior cannot work without
    attack_state: State | None = None


def _stalker() -> NPCBehavior:
    wander = NPCWanderState()
    search = NPCSearchState()
    attack = NPCAttackState()
    investigate = NPCInvestigateState()
    go_back = NPCReturnState()
    dead = NPCDeadState()

    transitions = {
        (wander, ACTION_SEARCH): search,
        (wander, ACTION_INVESTIGATE): investigate,
        (wander, ACTION_DIE): dead,
        (search, ACTION_RETURN): go_back,
        (search, ACTION_WANDER): wander,
        (search, ACTION_ATTACK): attack,
        (search, ACTION_DIE): dead,
        (attack, ACTION_SEARCH): search,
        (attack, ACTION_WANDER): wander,
        (attack, ACTION_DIE): dead,
        (investigate, ACTION_SEARCH): search,
        (investigate, ACTION_RETURN): go_back,
        (investigate, ACTION_WANDER): wander,
        (investigate, ACTION_DIE): dead,
        (go_back, ACTION_SEARCH): search,
        (go_back, ACTION_INVESTIGATE): investigate,
        (go_back, ACTION_WANDER): wander,
        (go_back, ACTION_DIE): dead,
    }
    return NPCBehavior(initial=wander, transitions=transitions, requires=frozenset({"melee", "movement"}), attack_state=attack)


def _shooter() -> NPCBehavior:
    guard = NPCGuardState()
    shoot = NPCShootState()
    dead = NPCDeadState()

    transitions = {
        (guard, ACTION_ATTACK): shoot,
        (guard, ACTION_DIE): dead,
        (shoot, ACTION_GUARD): guard,
        (shoot, ACTION_DIE): dead,
    }
    return NPCBehavior(initial=guard, transitions=transitions, requires=frozenset({"ranged"}), attack_state=shoot)


# Stateless states, so one instance of each behavior serves every NPC type
NPC_BEHAVIORS: dict[str, NPCBehavior] = {
    "stalker": _stalker(),
    "shooter": _shooter(),
}
