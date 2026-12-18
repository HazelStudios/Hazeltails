from collections.abc import Callable

from constants import (
    ACTION_ATTACK,
    ACTION_DIE,
    SOUND_HAZEL_HURT,
    SOUND_HAZEL_JUMP,
    SOUND_HAZEL_SHOOT,
    TEAM_PLAYER,
)
from entities.animated import Animated
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.player.constants import (
    ACTION_FALL,
    ACTION_JUMP,
    ACTION_LAND,
    ACTION_MOVE,
    ACTION_STOP,
    ACTION_WIN,
    ANIMATION_SHOOT,
)
from entities.player.hazel_states import IdleState, WalkState, JumpState, AttackState, FallState, WinState, DeadState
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
from entities.projectile.weapon import Weapon
from system.graphics.animation import Animator
from system.patterns.fsm import FSM
from system.physics.collider_grid import ColliderGrid
from system.physics.geometry import Rect, Vector2
from system.physics.movement import move_in


class Hazel(Hittable, Animated):
    """Player movement and collisions, independent of keyboard and camera"""
    team = TEAM_PLAYER
    idle_state = IdleState()
    walk_state = WalkState()
    jump_state = JumpState()
    fall_state = FallState()
    attack_state = AttackState()
    win_state = WinState()
    dead_state = DeadState()

    transitions = {
        # Idle transitions
        (idle_state, ACTION_MOVE): walk_state,
        (idle_state, ACTION_JUMP): jump_state,
        (idle_state, ACTION_FALL): fall_state,
        (idle_state, ACTION_ATTACK): attack_state,
        (idle_state, ACTION_WIN): win_state,
        (idle_state, ACTION_DIE): dead_state,
        # Walk transitions
        (walk_state, ACTION_STOP): idle_state,
        (walk_state, ACTION_JUMP): jump_state,
        (walk_state, ACTION_FALL): fall_state,
        (walk_state, ACTION_ATTACK): attack_state,
        (walk_state, ACTION_WIN): win_state,
        (walk_state, ACTION_DIE): dead_state,
        # Jump transitions
        (jump_state, ACTION_FALL): fall_state,
        (jump_state, ACTION_LAND): idle_state,
        (jump_state, ACTION_MOVE): walk_state,
        (jump_state, ACTION_ATTACK): attack_state,
        (jump_state, ACTION_WIN): win_state,
        (jump_state, ACTION_DIE): dead_state,
        # Fall transitions
        (fall_state, ACTION_LAND): idle_state,
        (fall_state, ACTION_MOVE): walk_state,
        (fall_state, ACTION_ATTACK): attack_state,
        (fall_state, ACTION_WIN): win_state,
        (fall_state, ACTION_DIE): dead_state,
        # Attack transitions
        (attack_state, ACTION_WIN): win_state,
        (attack_state, ACTION_DIE): dead_state,
    }

    def __init__(
        self,
        spawn: tuple[int, int],
        weapon: Weapon,
        melee: MeleeWeapon,
        animator: Animator,
        color: tuple[int, int, int],
        play_sound: Callable[[str], None],
    ):
        x, y = spawn
        width, height = PLAYER_SIZE
        self.position = Vector2(x, y)
        self.velocity = Vector2()
        self.rect = Rect(x, y, width, height)
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.facing = 1
        self.color = color  # bandana and health of this player
        self.play_sound = play_sound
        self.weapon = weapon
        self.melee = melee
        self.health = Health(PLAYER_MAX_HEALTH)
        self.invulnerability_time = PLAYER_INVULNERABILITY_TIME
        self.attack_timer = 0.0
        self.knockback_timer = 0.0
        self.shoot_timer = 0.0
        self.animator = animator
        self.fsm = FSM(self.idle_state, transitions=self.transitions, actor=self)

    def on_hurt(self, source):
        self.play_sound(SOUND_HAZEL_HURT)
        self.hurt_timer = PLAYER_HURT_POSE_TIME

    def on_death(self) -> None:
        self.play_sound(SOUND_HAZEL_HURT)
        self.fsm.trigger(ACTION_DIE, self)

    def win(self) -> None:
        self.fsm.trigger(ACTION_WIN, self)

    def knock_back(self, source) -> None:
        direction = 1 if self.rect.centerx > source.rect.centerx else -1
        speed, hop_speed = source.knockback
        self.velocity.update(direction * speed, -hop_speed)
        self.knockback_timer = PLAYER_KNOCKBACK_TIME
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0

    def respawn_at(self, topleft: tuple[int, int]) -> None:
        self.rect.x, self.rect.y = topleft
        self.position.update(self.rect.x, self.rect.y)
        self.velocity.update(0, 0)
        self.on_ground = False
        self.knockback_timer = 0.0
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.attack_timer = 0.0
        self.fsm.change_state(self.idle_state, self)  # it falls from there if the spawn has no ground

    def move_clear_of(self, other: Rect, ground: list[Rect]) -> None:
        """Step out of an overlap to whichever side of other has room, preferring the side Hazel is on."""
        if not self.rect.colliderect(other):
            return
        away = 1 if self.rect.centerx > other.centerx else -1
        for side in (away, -away):
            target = Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height)
            if side > 0:
                target.set_left(other.right)
            else:
                target.set_right(other.left)
            if not target.collideany(ground):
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
        self.play_sound(SOUND_HAZEL_JUMP)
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
            self.play_sound(SOUND_HAZEL_SHOOT)

    def update(self, dt, colliders: ColliderGrid) -> None:
        """Advance physics simulation, resolve collisions per axis, and synchronize state machine."""
        self.weapon.update(dt)
        self.melee.update(dt)
        self.update_hit_timers(dt)
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        if self.knockback_timer > 0:
            self.knockback_timer = max(0.0, self.knockback_timer - dt)
            if self.knockback_timer == 0:
                self.velocity.x = 0
        move_in(self, dt, colliders)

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

    def current_pose(self) -> str:
        return ANIMATION_SHOOT if self.shoot_timer > 0 else self.base_animation
