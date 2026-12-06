import random
from dataclasses import dataclass

from constants import ACTION_ATTACK, ANIMATION_ATTACK, ANIMATION_DEAD, ANIMATION_IDLE, ANIMATION_WALK
from entities.npc.constants import (
    ACTION_GUARD,
    ACTION_RETURN,
    ACTION_SEARCH,
    ACTION_WANDER,
    ANIMATION_RETURN,
    ANIMATION_SEARCH,
)
from system.fsm import State


@dataclass
class WanderData:
    timer: float = 0.0  # rest left before walking again
    center: float = 0.0  # middle of the area it paces
    direction: int = 1


@dataclass
class SearchData:
    repath_timer: float = 0.0


@dataclass
class TimerData:
    timer: float = 0.0  # time left to reach a spot, or to keep looking


@dataclass
class ElapsedData:
    elapsed: float = 0.0


@dataclass
class ShotData:
    elapsed: float = 0.0
    fired: bool = False


class NPCWanderState(State):
    def create_data(self) -> WanderData:
        return WanderData()

    def enter(self, actor):
        super().enter(actor)
        data: WanderData = actor.fsm.data
        data.center = actor.rect.centerx
        data.direction = actor.facing
        actor.perception.heading_to_last_seen = False
        actor.navigator.clear()
        actor.velocity.x = 0
        actor.set_animation(ANIMATION_IDLE)

    def update(self, actor, dt: float):
        data: WanderData = actor.fsm.data
        if actor.on_ground and actor.perception.can_see_target():
            actor.fsm.trigger(ACTION_SEARCH, actor)
            return
        if not actor.on_ground:
            return

        data.timer -= dt
        if data.timer > 0.0:
            return

        offset = actor.rect.centerx - data.center
        at_limit = offset * data.direction >= actor.flyweight.movement.wander_range / 2
        graph = actor.navigator.nav_graph
        front = actor.rect.right if data.direction > 0 else actor.rect.left - 1
        no_ground = not graph.has_ground_at(front, actor.rect.bottom)
        wall = graph.is_blocked(actor.rect.move(data.direction, 0))
        if at_limit or no_ground or wall:
            data.direction *= -1
            data.timer = random.uniform(*actor.flyweight.movement.wander_pause)
            actor.velocity.x = 0
            actor.set_animation(ANIMATION_IDLE)
            return

        actor.velocity.x = data.direction * actor.flyweight.movement.wander_speed
        actor.set_animation(ANIMATION_WALK)


class NPCReturnState(State):
    def create_data(self) -> TimerData:
        return TimerData()

    def enter(self, actor):
        super().enter(actor)
        data: TimerData = actor.fsm.data
        actor.perception.heading_to_last_seen = False
        actor.velocity.x = 0
        actor.navigator.go_to(actor.spawn_foot)
        data.timer = actor.flyweight.movement.return_timeout
        actor.set_animation(ANIMATION_RETURN)

    def update(self, actor, dt: float):
        data: TimerData = actor.fsm.data
        if actor.on_ground and actor.perception.can_see_target():
            actor.fsm.trigger(ACTION_SEARCH, actor)
            return

        data.timer -= dt
        arrived = actor.navigator.follow(actor.flyweight.movement.wander_speed)
        if actor.on_ground and (arrived or data.timer <= 0.0):
            actor.fsm.trigger(ACTION_WANDER, actor)


class NPCSearchState(State):
    def create_data(self) -> SearchData:
        return SearchData()

    def enter(self, actor):
        super().enter(actor)
        actor.perception.lost_timer = 0.0
        actor.navigator.clear()
        actor.set_animation(ANIMATION_SEARCH)

    def update(self, actor, dt: float):
        data: SearchData = actor.fsm.data
        perception = actor.perception
        visible = perception.can_see_target()
        perception.remember(visible, dt)
        if perception.heading_to_last_seen:
            patience = actor.flyweight.movement.trip_timeout
        else:
            patience = actor.flyweight.movement.memory_time
        forgotten = perception.lost_timer >= patience
        # Only give up on the ground, so a jump is never cut short
        if actor.on_ground and (not perception.has_target or forgotten):
            actor.fsm.trigger(ACTION_RETURN, actor)
            return

        if actor.on_ground and perception.has_target and self._engage(actor, data):
            return

        data.repath_timer -= dt
        if data.repath_timer <= 0.0 and actor.on_ground:
            data.repath_timer = actor.flyweight.movement.repath_interval
            if perception.heading_to_last_seen and not visible:
                goal = perception.last_seen
            else:
                goal = self._spot_beside(actor)
            actor.navigator.go_to(goal, max_range=actor.flyweight.movement.search_range)

        actor.navigator.follow()

    def _engage(self, actor, data: SearchData) -> bool:
        target = actor.perception.target.rect
        side = 1 if target.centerx >= actor.rect.centerx else -1
        if not actor.decision_rect(side).colliderect(target):
            return False
        actor.gaze = side
        actor.navigator.clear()
        data.repath_timer = 0.0
        gap = max(target.left - actor.rect.right, actor.rect.left - target.right)
        if gap < actor.flyweight.movement.attack_min_gap:
            for direction in (-side, side):
                if self._has_room(actor, direction):
                    actor.velocity.x = direction * actor.flyweight.movement.speed
                    return True
        actor.velocity.x = 0
        if actor.melee.can_attack():
            actor.facing = side
            actor.fsm.trigger(ACTION_ATTACK, actor)
        return True

    def _has_room(self, actor, side: int) -> bool:
        target = actor.perception.target.rect
        gap = actor.flyweight.movement.attack_min_gap
        if side > 0:
            far_edge = target.right + gap + actor.rect.width - 1
        else:
            far_edge = target.left - gap - actor.rect.width
        return actor.navigator.nav_graph.has_ground_at(far_edge, actor.rect.bottom)

    def _spot_beside(self, actor):
        target = actor.perception.target
        distance = (target.rect.width + actor.rect.width) / 2 + actor.flyweight.movement.attack_min_gap
        near = 1 if target.rect.centerx >= actor.rect.centerx else -1
        graph = actor.navigator.nav_graph
        has_ground = graph.has_ground_at if target.on_ground else graph.has_ground_below
        for side in (near, -near):
            x = target.rect.centerx - side * distance
            if has_ground(x, target.rect.bottom):
                return (x, target.rect.bottom)
        return target.rect.midbottom


class NPCAttackState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.attack_timer = 0.0
        actor.velocity.x = 0
        actor.navigator.clear()
        actor.melee.start(actor)
        actor.set_animation(ANIMATION_ATTACK)

    def update(self, actor, dt: float):
        actor.gaze = actor.melee.facing
        stats = actor.melee.stats
        actor.attack_timer += dt

        if actor.melee.is_active(actor.attack_timer):
            actor.melee.swing(actor)

        if actor.attack_timer >= stats.startup + stats.active + stats.recovery:
            actor.fsm.trigger(ACTION_SEARCH, actor)


class NPCInvestigateState(State):
    def create_data(self) -> TimerData:
        return TimerData()

    def enter(self, actor):
        super().enter(actor)
        actor.navigator.clear()
        if actor.on_ground:
            actor.velocity.x = 0
        actor.set_animation(ANIMATION_SEARCH)

    def update(self, actor, dt: float):
        data: TimerData = actor.fsm.data
        if actor.on_ground:
            if actor.perception.can_see_target():
                actor.fsm.trigger(ACTION_SEARCH, actor)
                return
            if actor.perception.hit_pending:
                self._go_check(actor, data)

        data.timer -= dt
        if actor.navigator.path:
            arrived = actor.navigator.follow()
            if arrived or (data.timer <= 0.0 and actor.on_ground):
                self._look(actor, data)
        elif actor.on_ground and data.timer <= 0.0:
            actor.fsm.trigger(ACTION_RETURN, actor)

    def _go_check(self, actor, data: TimerData):
        perception = actor.perception
        perception.hit_pending = False
        graph = actor.navigator.nav_graph
        goal_x = actor.rect.centerx + perception.hit_side * actor.flyweight.movement.investigate_distance
        spots = [
            node for node in graph.nodes
            if (node.x - actor.rect.centerx) * perception.hit_side > 0
        ]
        actor.navigator.clear()
        if spots:
            spot = min(spots, key=lambda node: abs(node.x - goal_x) + 3 * abs(node.y - actor.rect.bottom))
            actor.navigator.go_to(spot)
        if actor.navigator.path:
            data.timer = actor.flyweight.movement.trip_timeout
        else:
            self._look(actor, data)

    def _look(self, actor, data: TimerData):
        actor.velocity.x = 0
        actor.navigator.clear()
        actor.facing = actor.perception.hit_side
        data.timer = actor.flyweight.movement.look_time


class NPCDeadState(State):
    def create_data(self) -> ElapsedData:
        return ElapsedData()

    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.navigator.clear()
        actor.set_animation(ANIMATION_DEAD)

    def update(self, actor, dt: float):
        data: ElapsedData = actor.fsm.data
        data.elapsed += dt
        if data.elapsed >= actor.flyweight.respawn_delay:
            actor.respawn()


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
            if not actor.perception.can_see_target():
                actor.fsm.trigger(ACTION_GUARD, actor)
                return
            actor.weapon.fire_forward(actor)
            data.fired = True
        if data.elapsed >= ranged.startup + ranged.recovery:
            actor.fsm.trigger(ACTION_GUARD, actor)
