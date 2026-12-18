"""State pattern: what Hazel does in each state, the transitions are in hazel.py"""
from constants import (
    ANIMATION_ATTACK,
    ANIMATION_DEAD,
    ANIMATION_FALL,
    ANIMATION_IDLE,
    ANIMATION_JUMP,
    ANIMATION_WALK,
)
from entities.player.constants import (
    ACTION_FALL,
    ACTION_JUMP,
    ACTION_LAND,
    ACTION_MOVE,
    ACTION_STOP,
    ANIMATION_WIN,
)
from entities.player.settings import PLAYER_SPEED
from system.patterns.fsm import State


class IdleState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.set_animation(ANIMATION_IDLE)

    def handle_command(self, actor, command, value=None):
        if command == ACTION_MOVE and value:
            actor.velocity.x = value * PLAYER_SPEED
            return actor.walk_state
        if command == ACTION_JUMP and actor.try_jump():
            return actor.jump_state
        return None

    def update(self, actor, dt):
        if not actor.on_ground:
            actor.fsm.trigger(ACTION_FALL, actor)


class WalkState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.set_animation(ANIMATION_WALK)

    def handle_command(self, actor, command, value=None):
        if command == ACTION_MOVE and value:
            actor.velocity.x = value * PLAYER_SPEED
        elif command == ACTION_STOP:
            actor.velocity.x = 0
            return actor.idle_state
        elif command == ACTION_JUMP and actor.try_jump():
            return actor.jump_state
        return None

    def update(self, actor, dt):
        if not actor.on_ground:
            actor.fsm.trigger(ACTION_FALL, actor)


class JumpState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.set_animation(ANIMATION_JUMP)

    def handle_command(self, actor, command, value=None):
        if command == ACTION_MOVE and value:
            actor.velocity.x = value * PLAYER_SPEED
        elif command == ACTION_STOP:
            actor.velocity.x = 0
        return None

    def update(self, actor, dt):
        if actor.velocity.y >= 0:
            actor.fsm.trigger(ACTION_FALL, actor)

class AttackState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.attack_timer = 0.0
        actor.melee.start(actor) # cooldown + limpa already_hit + fixa o facing do ataque
        actor.set_animation(ANIMATION_ATTACK)

    def handle_command(self, actor, command, value=None):
        if command == ACTION_MOVE and value:
            actor.velocity.x = value * PLAYER_SPEED
        elif command == ACTION_STOP:
            actor.velocity.x = 0
        elif command == ACTION_JUMP:
            actor.try_jump()
        return None

    def update(self, actor, dt):
        stats = actor.melee.stats
        actor.attack_timer += dt
        t = actor.attack_timer

        if actor.melee.is_active(t):
            landed = actor.melee.swing(actor) # ignore who was already hit
            if landed:
                actor.weapon.replenish(landed)

        if t >= stats.startup + stats.active + stats.recovery:
            if not actor.on_ground:
                return actor.jump_state if actor.velocity.y < 0 else actor.fall_state
            return actor.walk_state if actor.velocity.x else actor.idle_state
        return None
    
class FallState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.set_animation(ANIMATION_FALL)

    def handle_command(self, actor, command, value=None):
        if command == ACTION_MOVE and value:
            actor.velocity.x = value * PLAYER_SPEED
        elif command == ACTION_STOP:
            actor.velocity.x = 0
        # A jump just after leaving the ground or a buffered jump on landing
        elif command == ACTION_JUMP and actor.try_jump():
            return actor.jump_state
        return None

    def update(self, actor, dt):
        if actor.on_ground:
            actor.fsm.trigger(ACTION_LAND, actor)


class WinState(State):
    """Ignores every command, only affacted by gravity"""

    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        # These poses would hide the animation
        actor.hurt_timer = 0.0
        actor.shoot_timer = 0.0
        actor.set_animation(ANIMATION_WIN)


class DeadState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.velocity.y = 0
        actor.set_animation(ANIMATION_DEAD)

    def update(self, actor, dt: float) -> None:
        pass