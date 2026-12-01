import pygame
from constants import ACTION_DIE, ACTION_INVESTIGATE, ACTION_KNOCKBACK, ACTION_WANDER, ANIMATION_IDLE
from entities.health import Health
from entities.hittable import Hittable
from entities.melee.melee_weapon import MeleeWeapon
from entities.npc.flyweight import NPCFlyweight
from settings import GRAVITY, MAX_FALL_SPEED
from system.fsm import FSM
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
        self.knockback_timer: float = 0.0
        self.interrupted_state = None  # state to resume after a knockback
        self.wander_timer: float = 0.0  # rest left, or time left to finish a trip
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

    def knock_back(self, direction: int, speed: float, duration: float):
        if not self.is_alive:
            return
        if self.fsm.current is not self.flyweight.knockback_state:
            # A push cancels the swing, afterwards it goes back to chasing
            attacking = self.fsm.current is self.attack_state
            self.interrupted_state = self.flyweight.search_state if attacking else self.fsm.current
        self.velocity.x = direction * speed
        self.knockback_timer = duration
        self.fsm.trigger(ACTION_KNOCKBACK, self)

    def respawn(self):
        self.health.reset()
        self.hit_flash_timer = 0.0
        self.melee.cooldown_timer = 0.0
        self.position.update(self.spawn)
        self.rect.topleft = self.spawn
        self.velocity.update(0, 0)
        self.path.clear()
        self.fsm.trigger(ACTION_WANDER, self)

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

        # Update the FSM after physics to ensure the state reflects the current situation
        self.gaze = 0
        self.fsm.update(self, dt)

        # It looks where it walks, being pushed does not turn it around
        if self.gaze:
            self.facing = self.gaze
        elif self.velocity.x and self.fsm.current is not self.flyweight.knockback_state:
            self.facing = 1 if self.velocity.x > 0 else -1
