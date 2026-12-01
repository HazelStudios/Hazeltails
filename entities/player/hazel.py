import pygame

from constants import (
    ACTION_DIE,
    ACTION_FALL,
    ACTION_JUMP,
    ACTION_LAND,
    ACTION_MOVE,
    ACTION_STOP,
    ACTION_ATTACK,
    ANIMATION_IDLE,
)
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.projectile.weapon import Weapon
from settings import (
    GRAVITY,
    MAX_FALL_SPEED,
    PLAYER_SIZE,
    COYOTE_TIME,
    JUMP_BUFFER_TIME,
    JUMP_SPEED,
    PLAYER_MAX_HEALTH,
    PLAYER_INVULNERABILITY_TIME,
)
from system.fsm import FSM
from entities.player.hazel_states import IdleState, WalkState, JumpState, AttackState, FallState, DeadState


class Hazel(Hittable):
    """Player movement and collisions, independent of keyboard and camera"""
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

    def __init__(self, spawn: tuple[int, int], weapon: Weapon, melee: MeleeWeapon):
        self.position = pygame.Vector2(spawn)
        self.velocity = pygame.Vector2()
        self.rect = pygame.Rect(spawn, PLAYER_SIZE)
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.facing = 1
        self.weapon = weapon
        self.melee = melee
        self.health = Health(PLAYER_MAX_HEALTH)
        self.invulnerability_time = PLAYER_INVULNERABILITY_TIME
        self.attack_timer = 0.0
        self.current_animation = ANIMATION_IDLE
        self.fsm = FSM(self.idle_state, transitions=self.transitions, actor=self)

    def set_animation(self, anim_name: str) -> None:
        """Update current animation identifier for renderer integration."""
        self.current_animation = anim_name

    def on_death(self) -> None:
        self.fsm.trigger(ACTION_DIE, self)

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
        x = self.rect.right if self.facing > 0 else self.rect.left
        self.weapon.fire(self, (x, self.rect.centery), self.facing)

    def update(self, dt: float, platforms: list[pygame.Rect]) -> None:
        """Advance physics simulation, resolve collisions per axis, and synchronize state machine."""
        self.weapon.update(dt)
        self.melee.update(dt)
        self.update_hit_timers(dt)
        self.velocity.y = min(self.velocity.y + GRAVITY * dt, MAX_FALL_SPEED)

        # Resolve each axis separately so touching a wall does not stop a fall
        self.position.x += self.velocity.x * dt
        self.rect.x = round(self.position.x)
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity.x > 0:
                    self.rect.right = platform.left
                elif self.velocity.x < 0:
                    self.rect.left = platform.right
                else:
                    continue
                self.position.x = self.rect.x
                self.velocity.x = 0

        self.position.y += self.velocity.y * dt
        self.rect.y = round(self.position.y)
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity.y > 0:
                    self.rect.bottom = platform.top
                    self.on_ground = True
                elif self.velocity.y < 0:
                    self.rect.top = platform.bottom
                else:
                    continue
                self.position.y = self.rect.y
                self.velocity.y = 0

        # Rect uses integers: a tiny downward step may not overlap the floor yet
        if self.velocity.y >= 0:
            self.on_ground = any(
                self.rect.bottom == platform.top
                and self.rect.left < platform.right
                and self.rect.right > platform.left
                for platform in platforms
            )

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