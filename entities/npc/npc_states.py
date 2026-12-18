"""State pattern: the states that every kind of NPC uses"""
from constants import ANIMATION_DEAD
from system.patterns.fsm import State


class NPCDeadState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.navigator.clear()
        actor.set_animation(ANIMATION_DEAD)
