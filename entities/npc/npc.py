from collections.abc import Callable

from constants import ACTION_DIE, ANIMATION_FALL, ANIMATION_IDLE, ANIMATION_JUMP, TEAM_ENEMY
from entities.animated import Animated
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.npc.components import PathFollower, Perception
from entities.npc.constants import ACTION_INVESTIGATE
from entities.npc.flyweight import NPCFlyweight
from entities.npc.settings import NPC_HURT_POSE_TIME
from entities.projectile.weapon import Weapon
from system.graphics.animation import Animator
from system.pathfinding import PlatformNavGraph
from system.patterns.fsm import FSM
from system.physics.collider_grid import ColliderGrid
from system.physics.geometry import Rect, Vector2
from system.physics.movement import move_in


class NPC(Hittable, Animated):
    team = TEAM_ENEMY

    def __init__(
        self,
        spawn: tuple[int, int],
        flyweight: NPCFlyweight,
        nav_graph: PlatformNavGraph,
        targets: list,
        animator: Animator,
        play_sound: Callable[[str], None],
        melee: MeleeWeapon | None = None,
        weapon: Weapon | None = None,
        facing: int = 1,
        kind: str = "",
    ):
        self.kind = kind  # key of NPC_TYPES
        self.flyweight = flyweight
        self.melee = melee
        self.weapon = weapon
        self.play_sound = play_sound
        self.health = Health(flyweight.max_health)

        self.spawn = spawn
        x, y = spawn
        width, height = self.flyweight.size
        self.position = Vector2(x, y)
        self.velocity = Vector2()
        self.rect = Rect(x, y, width, height)
        self.on_ground = False
        self.animator = animator
        self.facing = facing  # 1 for right, -1 for left
        self.gaze: int = 0  # side a state wants it to look at, 0 to look where it walks
        self.attack_timer: float = 0.0  # time since the current swing started

        self.perception = Perception(self, targets, flyweight.vision_size, nav_graph.ground)
        # Also used by the dead state, so an NPC that never moves still needs one
        movement = flyweight.movement
        speed, jump_speed = (movement.speed, movement.jump_speed) if movement is not None else (0.0, 0.0)
        self.navigator = PathFollower(self, nav_graph, speed, jump_speed)

        # Started after construction: entering a state reads self.fsm.data
        behavior = self.flyweight.behavior
        self.fsm = FSM(behavior.initial, transitions=behavior.transitions)
        self.fsm.start(self)

    @property
    def damage(self) -> float:
        return self.flyweight.contact_damage

    @property
    def knockback(self) -> tuple[float, float] | None:
        return self.flyweight.knockback

    def use_nav_graph(self, nav_graph: PlatformNavGraph):
        """Called when the barriers open: there are new paths and more to see"""
        self.navigator.nav_graph = nav_graph
        self.perception.obstacles = nav_graph.ground

    def on_death(self):
        self.play_sound(self.flyweight.death_sound)
        self.fsm.trigger(ACTION_DIE, self)

    def on_hurt(self, source):
        self.play_sound(self.flyweight.hurt_sound)
        self.hurt_timer = NPC_HURT_POSE_TIME
        if self.flyweight.fixed_facing:
            return
        self.perception.notice_hit(-source.direction)
        self.facing = self.perception.hit_side
        self.fsm.trigger(ACTION_INVESTIGATE, self)

    @property
    def spawn_foot(self) -> tuple[float, float]:
        width, height = self.flyweight.size
        return (self.spawn[0] + width / 2, self.spawn[1] + height)

    @property
    def attack_state(self):
        return self.flyweight.behavior.attack_state

    def current_pose(self) -> str:
        """The same state can run, wait or jump, so the movement decides"""
        if self.flyweight.movement is None:
            return self.base_animation
        if not self.on_ground:
            return ANIMATION_JUMP if self.velocity.y < 0 else ANIMATION_FALL
        return self.base_animation if self.velocity.x else ANIMATION_IDLE

    def decision_rect(self, side: int) -> Rect:
        reach, height = self.flyweight.movement.attack_decision_size
        rect = Rect(0, 0, self.rect.width // 2 + reach, height)
        offset_y = self.melee.stats.offset[1] if self.melee is not None else 0
        rect.set_center(self.rect.centerx, self.rect.centery + offset_y)
        if side > 0:
            rect.set_left(self.rect.centerx)
        else:
            rect.set_right(self.rect.centerx)
        return rect

    def update(self, dt, colliders: ColliderGrid):
        """Advance physics simulation, resolve collisions per axis, and synchronize state machine."""
        self.update_hit_timers(dt)
        if self.melee is not None:
            self.melee.update(dt)
        if self.weapon is not None:
            self.weapon.update(dt)
        move_in(self, dt, colliders)

        # Update the FSM after physics to ensure the state reflects the current situation
        self.gaze = 0
        if self.is_alive:
            self.perception.choose_target()
        self.fsm.update(self, dt)
        self.update_animation(dt)

        if self.flyweight.fixed_facing:
            return

        # It looks where it walks
        if self.gaze:
            self.facing = self.gaze
        elif self.velocity.x:
            self.facing = 1 if self.velocity.x > 0 else -1
