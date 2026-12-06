import pygame
from constants import ACTION_DIE, ANIMATION_IDLE
from entities.npc.constants import ACTION_INVESTIGATE
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.npc.components import PathFollower, Perception
from entities.npc.flyweight import NPCFlyweight
from entities.projectile.weapon import Weapon
from system.fsm import FSM
from system.physics import move_and_collide
from system.pathfinding import PlatformNavGraph


class NPC(Hittable):
    team = "enemy"

    def __init__(
        self,
        spawn: tuple[int, int],
        flyweight: NPCFlyweight,
        nav_graph: PlatformNavGraph,
        target,
        melee: MeleeWeapon | None = None,
        weapon: Weapon | None = None,
        facing: int = 1,
    ):
        self.flyweight = flyweight
        self.melee = melee
        self.weapon = weapon
        self.health = Health(flyweight.max_health)

        self.spawn = spawn
        self.position = pygame.Vector2(spawn)
        self.velocity = pygame.Vector2()
        self.rect = pygame.Rect(spawn, self.flyweight.size)
        self.on_ground = False
        self.current_animation = ANIMATION_IDLE
        self.spawn_facing = facing
        self.facing = facing  # 1 for right, -1 for left
        self.gaze: int = 0  # side a state wants it to look at, 0 to look where it walks
        self.attack_timer: float = 0.0  # time since the current swing started

        self.perception = Perception(self, target, flyweight.vision_size, nav_graph.platforms)
        self.navigator = PathFollower(self, nav_graph, flyweight.speed, flyweight.jump_speed)

        # Started after construction: entering a state reads self.fsm.data
        behavior = self.flyweight.behavior
        self.fsm = FSM(behavior.initial, transitions=behavior.transitions)
        self.fsm.start(self)

    def on_death(self):
        self.fsm.trigger(ACTION_DIE, self)

    def on_hurt(self, source):
        if self.flyweight.fixed_facing:
            return
        self.perception.notice_hit(-source.direction)
        self.facing = self.perception.hit_side
        self.fsm.trigger(ACTION_INVESTIGATE, self)

    def respawn(self):
        self.health.reset()
        self.hit_flash_timer = 0.0
        self.invulnerable_timer = 0.0
        if self.melee:
            self.melee.cooldown_timer = 0.0
        if self.weapon:
            self.weapon.cooldown_timer = 0.0
        self.position.update(self.spawn)
        self.rect.topleft = self.spawn
        self.velocity.update(0, 0)
        self.facing = self.spawn_facing
        self.perception.reset()
        self.navigator.clear()
        initial = self.flyweight.behavior.initial
        if self.fsm.current is initial:
            self.fsm.start(self)  # already there: start it again from the spawn
        else:
            self.fsm.change_state(initial, self)

    @property
    def spawn_foot(self) -> tuple[float, float]:
        width, height = self.flyweight.size
        return (self.spawn[0] + width / 2, self.spawn[1] + height)

    @property
    def attack_state(self):
        return self.flyweight.behavior.attack_state

    def set_animation(self, anim_name):
        """Update current animation identifier for renderer integration."""
        self.current_animation = anim_name

    def decision_rect(self, side: int) -> pygame.Rect:
        reach, height = self.flyweight.attack_decision_size
        rect = pygame.Rect(0, 0, self.rect.width // 2 + reach, height)
        offset_y = self.melee.stats.offset[1] if self.melee else 0
        rect.centery = self.rect.centery + offset_y
        if side > 0:
            rect.left = self.rect.centerx
        else:
            rect.right = self.rect.centerx
        return rect

    def update(self, dt, platforms: list[pygame.Rect]):
        """Advance physics simulation, resolve collisions per axis, and synchronize state machine."""
        self.update_hit_timers(dt)
        if self.melee:
            self.melee.update(dt)
        if self.weapon:
            self.weapon.update(dt)
        move_and_collide(self, dt, platforms)

        # Update the FSM after physics to ensure the state reflects the current situation
        self.gaze = 0
        self.fsm.update(self, dt)

        # It looks where it walks
        if self.gaze:
            self.facing = self.gaze
        elif self.velocity.x:
            self.facing = 1 if self.velocity.x > 0 else -1
