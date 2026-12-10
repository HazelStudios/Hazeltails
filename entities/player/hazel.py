import pygame

from constants import ACTION_ATTACK, ACTION_DIE, ANIMATION_ATTACK, ANIMATION_IDLE, TEAM_PLAYER
from entities.player.constants import (
    ACTION_FALL,
    ACTION_JUMP,
    ACTION_LAND,
    ACTION_MOVE,
    ACTION_STOP,
    ANIMATION_HURT,
    ANIMATION_SHOOT,
)
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.projectile.weapon import Weapon
from entities.player.settings import (
    PLAYER_SIZE,
    COYOTE_TIME,
    JUMP_BUFFER_TIME,
    JUMP_SPEED,
    PLAYER_MAX_HEALTH,
    PLAYER_INVULNERABILITY_TIME,
    PLAYER_KNOCKBACK_TIME,
    PLAYER_HURT_POSE_TIME,
    PLAYER_SHOOT_POSE_TIME,
)
from system.animation import Animator
from system.fsm import FSM
from system.physics import move_and_collide
from entities.player.hazel_states import IdleState, WalkState, JumpState, AttackState, FallState, DeadState
from world.objects import WorldObject


class Hazel(Hittable):
    """Player movement and collisions, independent of keyboard and camera"""
    team = TEAM_PLAYER
    idle_state = IdleState()
    walk_state = WalkState()
    jump_state = JumpState()
    fall_state = FallState()
    attack_state = AttackState()
    dead_state = DeadState()

    transitions = {
        # Idle transitions
        (idle_state, ACTION_MOVE): walk_state,
        (idle_state, ACTION_JUMP): jump_state,
        (idle_state, ACTION_FALL): fall_state,
        (idle_state, ACTION_ATTACK): attack_state,
        (idle_state, ACTION_DIE): dead_state,
        # Walk transitions
        (walk_state, ACTION_STOP): idle_state,
        (walk_state, ACTION_JUMP): jump_state,
        (walk_state, ACTION_FALL): fall_state,
        (walk_state, ACTION_ATTACK): attack_state,
        (walk_state, ACTION_DIE): dead_state,
        # Jump transitions
        (jump_state, ACTION_FALL): fall_state,
        (jump_state, ACTION_LAND): idle_state,
        (jump_state, ACTION_MOVE): walk_state,
        (jump_state, ACTION_ATTACK): attack_state,
        (jump_state, ACTION_DIE): dead_state,
        # Fall transitions
        (fall_state, ACTION_LAND): idle_state,
        (fall_state, ACTION_MOVE): walk_state,
        (fall_state, ACTION_ATTACK): attack_state,
        (fall_state, ACTION_DIE): dead_state,
        # Attack transitions
        (attack_state, ACTION_DIE): dead_state,
    }

    def __init__(
        self,
        spawn: tuple[int, int],
        weapon: Weapon,
        melee: MeleeWeapon,
        animator: Animator,
        color: tuple[int, int, int],
    ):
        self.position = pygame.Vector2(spawn)
        self.velocity = pygame.Vector2()
        self.rect = pygame.Rect(spawn, PLAYER_SIZE)
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.facing = 1
        self.color = color  # bandana and health of this player
        self.weapon = weapon
        self.melee = melee
        self.health = Health(PLAYER_MAX_HEALTH)
        self.invulnerability_time = PLAYER_INVULNERABILITY_TIME
        self.attack_timer = 0.0
        self.knockback_timer = 0.0
        self.shoot_timer = 0.0
        self.hurt_timer = 0.0
        self.animator = animator
        self.base_animation = ANIMATION_IDLE
        self.fsm = FSM(self.idle_state, transitions=self.transitions, actor=self)

    def set_animation(self, anim_name: str) -> None:
        """Called by a state when it is entered."""
        if anim_name == ANIMATION_ATTACK:
            # The variant is picked once, so the frames stay in step with the attack phases
            self.animator.play(f"{self.base_animation}_attack", anim_name, restart=True)
        else:
            self.animator.play(anim_name, restart=True)
        self.base_animation = anim_name

    def on_hurt(self, source):
        self.hurt_timer = PLAYER_HURT_POSE_TIME

    def on_death(self) -> None:
        self.fsm.trigger(ACTION_DIE, self)

    def knock_back(self, source) -> None:
        direction = 1 if self.rect.centerx > source.rect.centerx else -1
        speed, hop_speed = source.knockback
        self.velocity.update(direction * speed, -hop_speed)
        self.knockback_timer = PLAYER_KNOCKBACK_TIME
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0

    def respawn_at(self, topleft: tuple[int, int]) -> None:
        self.rect.topleft = topleft
        self.position.update(topleft)
        self.velocity.update(0, 0)
        self.on_ground = False
        self.knockback_timer = 0.0
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.attack_timer = 0.0
        self.fsm.change_state(self.idle_state, self)  # it falls from there if the spawn has no ground

    def move_clear_of(self, other: pygame.Rect, ground: list[pygame.Rect]) -> None:
        """Step out of an overlap to whichever side of other has room, preferring the side Hazel is on."""
        if not self.rect.colliderect(other):
            return
        away = 1 if self.rect.centerx > other.centerx else -1
        for side in (away, -away):
            target = self.rect.copy()
            if side > 0:
                target.left = other.right
            else:
                target.right = other.left
            if target.collidelist(ground) == -1:
                self.rect.x = target.x
                self.position.x = target.x
                self.velocity.x = side * abs(self.velocity.x)
                return

    def move(self, direction: int) -> None:
        """Forward movement to the current state."""
        if not self.is_alive:
            return
        if direction != 0:
            self.facing = direction
        action = ACTION_MOVE if direction != 0 else ACTION_STOP
        self.fsm.handle_command(self, action, direction)

    def jump(self) -> None:
        """Buffer the jump, then forward it to the current state."""
        if not self.is_alive:
            return
        self.jump_buffer_timer = JUMP_BUFFER_TIME
        self.fsm.handle_command(self, ACTION_JUMP)

    def try_jump(self) -> bool:
        """Jump if on ground or within coyote time."""
        if self.coyote_timer <= 0.0:
            return False
        self.velocity.y = -JUMP_SPEED
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        return True
    
    def melee_attack(self) -> None:
        """Start a melee attack if off cooldown, the transition table decides from which states."""
        if self.is_alive and self.melee.can_attack():
            self.fsm.trigger(ACTION_ATTACK, self)

    def shoot(self) -> None:
        """Fire horizontally towards the facing side."""
        if not self.is_alive:
            return
        if self.weapon.fire_forward(self):
            self.shoot_timer = PLAYER_SHOOT_POSE_TIME

    def update(self, dt: float, objects: list[WorldObject]) -> None:
        """Advance physics simulation, resolve collisions per axis, and synchronize state machine."""
        self.weapon.update(dt)
        self.melee.update(dt)
        self.update_hit_timers(dt)
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        self.hurt_timer = max(0.0, self.hurt_timer - dt)
        if self.knockback_timer > 0:
            self.knockback_timer = max(0.0, self.knockback_timer - dt)
            if self.knockback_timer == 0:
                self.velocity.x = 0
        move_and_collide(self, dt, objects)

        # If on ground resets grace timer
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        # A jump pressed shortly before landing is replayed once the ground is reached
        self.jump_buffer_timer = max(0.0, self.jump_buffer_timer - dt)
        if self.is_alive and self.jump_buffer_timer > 0 and self.on_ground:
            self.fsm.handle_command(self, ACTION_JUMP)

        # Update the FSM after physics to ensure the state reflects the current situation
        self.fsm.update(self, dt)
        self.update_animation(dt)

    def update_animation(self, dt: float) -> None:
        """Short poses play over the state's animation, except while attacking or dead"""
        if self.is_alive and self.fsm.current is not self.attack_state:
            if self.hurt_timer > 0:
                self.animator.play(ANIMATION_HURT)
            elif self.shoot_timer > 0:
                self.animator.play(f"{self.base_animation}_shoot", ANIMATION_SHOOT)
            else:
                self.animator.play(self.base_animation)
        self.animator.update(dt)