import pygame
from constants import ACTION_DIE, ACTION_INVESTIGATE, ACTION_WANDER, ANIMATION_IDLE
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.npc.flyweight import NPCFlyweight
from system.fsm import FSM
from system.physics import move_and_collide
from system.pathfinding import PlatformNavGraph, Waypoint


class NPC(Hittable):

    def __init__(
        self,
        spawn: tuple[int, int],
        flyweight: NPCFlyweight,
        nav_graph: PlatformNavGraph,
        target,
        melee: MeleeWeapon,
    ):
        self.flyweight = flyweight
        self.nav_graph = nav_graph
        self.target = target
        self.melee = melee
        self.health = Health(flyweight.max_health)

        self.spawn = spawn
        self.position = pygame.Vector2(spawn)
        self.velocity = pygame.Vector2()
        self.rect = pygame.Rect(spawn, self.flyweight.size)
        self.on_ground = False
        self.current_animation = ANIMATION_IDLE
        self.facing = 1  # 1 for right, -1 for left

        # External A* pathfinding data
        self.path: list[Waypoint] = []
        self.repath_timer: float = 0.0
        self.attack_timer: float = 0.0  # time since the current swing started
        self.gaze: int = 0  # side a state wants it to look at, 0 to look where it walks
        self.dead_timer: float = 0.0
        self.wander_timer: float = 0.0  # rest left, or time left to reach a spot
        self.wander_center: float = 0.0  # middle of the area it paces
        self.wander_direction: int = 1
        self.lost_timer: float = 0.0  # time since the target was last seen
        self.last_seen = pygame.Vector2()  # where the target last stood in sight
        self.heading_to_last_seen = False
        self.hit_side: int = 0  # side the last hit came from, 1 for right and -1 for left
        self.hit_pending = False  # a hit that still has to be investigated

        self.fsm = FSM(
            self.flyweight.wander_state,
            transitions=self.flyweight.transitions,
            actor=self,
        )

    def on_death(self):
        self.fsm.trigger(ACTION_DIE, self)

    def on_hurt(self, source):
        self.hit_side = -source.direction
        self.hit_pending = True
        self.facing = self.hit_side
        self.lost_timer = 0.0
        self.fsm.trigger(ACTION_INVESTIGATE, self)

    def respawn(self):
        self.health.reset()
        self.hit_flash_timer = 0.0
        self.melee.cooldown_timer = 0.0
        self.position.update(self.spawn)
        self.rect.topleft = self.spawn
        self.velocity.update(0, 0)
        self.path.clear()
        self.facing = 1
        self.wander_center = self.rect.centerx
        self.wander_direction = 1
        self.wander_timer = 0.0
        self.fsm.trigger(ACTION_WANDER, self)

    @property
    def spawn_foot(self) -> tuple[float, float]:
        width, height = self.flyweight.size
        return (self.spawn[0] + width / 2, self.spawn[1] + height)

    @property
    def attack_state(self):
        return self.flyweight.attack_state

    def set_animation(self, anim_name):
        """Update current animation identifier for renderer integration."""
        self.current_animation = anim_name

    def vision_rect(self) -> pygame.Rect:
        """World rect in front of the NPC where it notices its target"""
        rect = pygame.Rect((0, 0), self.flyweight.vision_size)
        if self.facing > 0:
            rect.midleft = self.rect.center
        else:
            rect.midright = self.rect.center
        return rect

    def can_see_target(self) -> bool:
        if self.target is None or not self.target.is_alive:
            return False
        return self.vision_rect().colliderect(self.target.rect)

    def decision_rect(self, side: int) -> pygame.Rect:
        reach, height = self.flyweight.attack_decision_size
        rect = pygame.Rect(0, 0, self.rect.width // 2 + reach, height)
        rect.centery = self.rect.centery + self.melee.stats.offset[1]
        if side > 0:
            rect.left = self.rect.centerx
        else:
            rect.right = self.rect.centerx
        return rect

    def update(self, dt, platforms: list[pygame.Rect]):
        """Advance physics simulation, resolve collisions per axis, and synchronize state machine."""
        self.update_hit_timers(dt)
        self.melee.update(dt)
        move_and_collide(self, dt, platforms)

        # Update the FSM after physics to ensure the state reflects the current situation
        self.gaze = 0
        self.fsm.update(self, dt)

        # It looks where it walks
        if self.gaze:
            self.facing = self.gaze
        elif self.velocity.x:
            self.facing = 1 if self.velocity.x > 0 else -1
