"""State pattern: what the shooter does in each state, the transitions are in behaviors.py"""
from dataclasses import dataclass

from constants import ACTION_ATTACK, ANIMATION_ATTACK, ANIMATION_IDLE
from entities.npc.constants import ACTION_GUARD
from system.patterns.fsm import State


@dataclass
class ShotData:
    elapsed: float = 0.0
    fired: bool = False


class NPCGuardState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.set_animation(ANIMATION_IDLE)

    def update(self, actor, dt: float):
        if actor.on_ground and actor.perception.can_see_target() and actor.weapon.can_fire():
            actor.fsm.trigger(ACTION_ATTACK, actor)


class NPCShootState(State):
    def create_data(self) -> ShotData:
        return ShotData()

    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.set_animation(ANIMATION_ATTACK)

    def update(self, actor, dt: float):
        data: ShotData = actor.fsm.data
        ranged = actor.flyweight.ranged
        data.elapsed += dt
        if not data.fired and data.elapsed >= ranged.startup:
            forward, up = ranged.muzzle
            origin = (actor.rect.centerx + actor.facing * forward, actor.rect.bottom - up)
            actor.weapon.fire(actor, origin, actor.facing)
            actor.play_sound(ranged.sound)
            data.fired = True
        if data.elapsed >= ranged.startup + ranged.recovery:
            actor.fsm.trigger(ACTION_GUARD, actor)
