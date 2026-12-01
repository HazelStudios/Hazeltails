import random

import pygame
from constants import (
    ACTION_ATTACK,
    ACTION_RETURN,
    ACTION_SEARCH,
    ACTION_WANDER,
    ANIMATION_ATTACK,
    ANIMATION_DEAD,
    ANIMATION_IDLE,
    ANIMATION_RETURN,
    ANIMATION_SEARCH,
    ANIMATION_WALK,
)
from settings import (
    NPC_EDGE_WAYPOINT_TOLERANCE_X,
    NPC_LAUNCH_TOLERANCE_X,
    NPC_REPATH_INTERVAL,
    NPC_WAYPOINT_TOLERANCE_X,
    NPC_WAYPOINT_TOLERANCE_Y,
)
from system.fsm import State
from system.pathfinding import PathAction


class _PathFollowMixin:

    def _follow_current_path(self, actor, walk_speed: float | None = None) -> bool:
        if not actor.path:
            actor.velocity.x = 0
            return True

        waypoint = actor.path[0]
        foot = pygame.Vector2(actor.rect.midbottom)

        dx = waypoint.position.x - foot.x
        dy = waypoint.position.y - foot.y

        next_is_edge_action = len(actor.path) > 1 and actor.path[1].action.is_edge_action
        if next_is_edge_action:
            x_tolerance = NPC_EDGE_WAYPOINT_TOLERANCE_X
        else:
            x_tolerance = NPC_WAYPOINT_TOLERANCE_X

        if waypoint.action.is_edge_action:
            reached = actor.on_ground and abs(dx) <= NPC_LAUNCH_TOLERANCE_X and abs(dy) <= 10
        else:
            reached = abs(dx) <= x_tolerance and abs(dy) <= NPC_WAYPOINT_TOLERANCE_Y

        if reached:
            actor.path.pop(0)
            if not actor.path:
                actor.velocity.x = 0
                return True
            waypoint = actor.path[0]
            dx = waypoint.position.x - foot.x
            dy = waypoint.position.y - foot.y

        if abs(dx) > 3:
            direction = 1 if dx > 0 else -1
            slow = walk_speed and actor.on_ground and waypoint.action == PathAction.WALK
            actor.velocity.x = direction * (walk_speed if slow else actor.flyweight.speed)
        else:
            actor.velocity.x = 0

        # walking must never end in a pit
        if waypoint.action == PathAction.WALK and actor.on_ground and actor.velocity.x:
            front = actor.rect.right if actor.velocity.x > 0 else actor.rect.left - 1
            if not actor.nav_graph.has_ground_below(front, actor.rect.bottom):
                actor.velocity.x = 0

        if waypoint.action == PathAction.JUMP and actor.on_ground:
            actor.velocity.y = -actor.flyweight.jump_speed
            actor.on_ground = False

        return False


class NPCWanderState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.heading_to_last_seen = False
        actor.path.clear()
        actor.velocity.x = 0
        actor.wander_center = actor.rect.centerx
        actor.wander_timer = 0.0
        actor.set_animation(ANIMATION_IDLE)

    def update(self, actor, dt: float):
        if actor.on_ground and actor.can_see_target():
            actor.fsm.trigger(ACTION_SEARCH, actor)
            return
        if not actor.on_ground:
            return

        actor.wander_timer -= dt
        if actor.wander_timer > 0.0:
            return

        offset = actor.rect.centerx - actor.wander_center
        at_limit = offset * actor.wander_direction >= actor.flyweight.wander_range / 2
        front = actor.rect.right if actor.wander_direction > 0 else actor.rect.left - 1
        if at_limit or not actor.nav_graph.has_ground_at(front, actor.rect.bottom):
            actor.wander_direction *= -1
            actor.wander_timer = random.uniform(*actor.flyweight.wander_pause)
            actor.velocity.x = 0
            actor.set_animation(ANIMATION_IDLE)
            return

        actor.velocity.x = actor.wander_direction * actor.flyweight.wander_speed
        actor.set_animation(ANIMATION_WALK)


class NPCReturnState(State, _PathFollowMixin):
    def enter(self, actor):
        super().enter(actor)
        actor.heading_to_last_seen = False
        actor.velocity.x = 0
        actor.path = actor.nav_graph.find_path(
            actor.rect.midbottom,
            actor.spawn_foot,
            allow_jumps=False,
        )
        actor.wander_timer = actor.flyweight.return_timeout
        actor.set_animation(ANIMATION_RETURN)

    def update(self, actor, dt: float):
        if actor.on_ground and actor.can_see_target():
            actor.fsm.trigger(ACTION_SEARCH, actor)
            return

        actor.wander_timer -= dt
        arrived = self._follow_current_path(actor, actor.flyweight.wander_speed)
        if actor.on_ground and (arrived or actor.wander_timer <= 0.0):
            actor.fsm.trigger(ACTION_WANDER, actor)


class NPCSearchState(State, _PathFollowMixin):
    def enter(self, actor):
        super().enter(actor)
        actor.repath_timer = 0.0
        actor.lost_timer = 0.0
        actor.path.clear()
        actor.set_animation(ANIMATION_SEARCH)

    def update(self, actor, dt: float):
        visible = actor.can_see_target()
        self._remember_target(actor, visible, dt)
        target_gone = actor.target is None or not actor.target.is_alive
        if actor.heading_to_last_seen:
            patience = actor.flyweight.trip_timeout
        else:
            patience = actor.flyweight.memory_time
        forgotten = actor.lost_timer >= patience
        # Only give up on the ground, so a jump is never cut short
        if actor.on_ground and (target_gone or forgotten):
            actor.fsm.trigger(ACTION_RETURN, actor)
            return

        if actor.on_ground and not target_gone and self._engage(actor):
            return

        actor.repath_timer -= dt
        if actor.repath_timer <= 0.0 and actor.on_ground:
            actor.repath_timer = NPC_REPATH_INTERVAL
            if actor.heading_to_last_seen and not visible:
                goal = actor.last_seen
            else:
                goal = self._spot_beside(actor)
            actor.path = actor.nav_graph.find_path(
                actor.rect.midbottom,
                goal,
                max_range=actor.flyweight.search_range,
            )

        self._follow_current_path(actor)

    def _engage(self, actor) -> bool:
        target = actor.target.rect
        side = 1 if target.centerx >= actor.rect.centerx else -1
        if not actor.decision_rect(side).colliderect(target):
            return False
        actor.gaze = side
        actor.path.clear()
        actor.repath_timer = 0.0
        gap = max(target.left - actor.rect.right, actor.rect.left - target.right)
        if gap < actor.flyweight.attack_min_gap:
            for direction in (-side, side):
                if self._has_room(actor, direction):
                    actor.velocity.x = direction * actor.flyweight.speed
                    return True
        actor.velocity.x = 0
        if actor.melee.can_attack():
            actor.facing = side
            actor.fsm.trigger(ACTION_ATTACK, actor)
        return True

    def _has_room(self, actor, side: int) -> bool:
        target = actor.target.rect
        gap = actor.flyweight.attack_min_gap
        if side > 0:
            far_edge = target.right + gap + actor.rect.width - 1
        else:
            far_edge = target.left - gap - actor.rect.width
        return actor.nav_graph.has_ground_at(far_edge, actor.rect.bottom)

    def _spot_beside(self, actor):
        target = actor.target
        distance = (target.rect.width + actor.rect.width) / 2 + actor.flyweight.attack_min_gap
        near = 1 if target.rect.centerx >= actor.rect.centerx else -1
        graph = actor.nav_graph
        has_ground = graph.has_ground_at if target.on_ground else graph.has_ground_below
        for side in (near, -near):
            x = target.rect.centerx - side * distance
            if has_ground(x, target.rect.bottom):
                return (x, target.rect.bottom)
        return target.rect.midbottom

    def _remember_target(self, actor, visible: bool, dt: float):
        if visible:
            actor.lost_timer = 0.0
            if actor.target.on_ground:
                actor.last_seen.update(actor.target.rect.midbottom)
                actor.heading_to_last_seen = True
            return

        actor.lost_timer += dt
        if actor.heading_to_last_seen and self._is_at(actor, actor.last_seen):
            actor.heading_to_last_seen = False
            actor.lost_timer = 0.0

    def _is_at(self, actor, spot: pygame.Vector2) -> bool:
        x, y = actor.rect.midbottom
        return abs(spot.x - x) <= actor.rect.width and abs(spot.y - y) <= NPC_WAYPOINT_TOLERANCE_Y


class NPCAttackState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.attack_timer = 0.0
        actor.velocity.x = 0
        actor.path.clear()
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


class NPCInvestigateState(State, _PathFollowMixin):
    def enter(self, actor):
        super().enter(actor)
        actor.path.clear()
        if actor.on_ground:
            actor.velocity.x = 0
        actor.set_animation(ANIMATION_SEARCH)

    def update(self, actor, dt: float):
        if actor.on_ground:
            if actor.can_see_target():
                actor.fsm.trigger(ACTION_SEARCH, actor)
                return
            if actor.hit_pending:
                self._go_check(actor)

        actor.wander_timer -= dt
        if actor.path:
            arrived = self._follow_current_path(actor)
            if arrived or (actor.wander_timer <= 0.0 and actor.on_ground):
                self._look(actor)
        elif actor.on_ground and actor.wander_timer <= 0.0:
            actor.fsm.trigger(ACTION_RETURN, actor)

    def _go_check(self, actor):
        actor.hit_pending = False
        goal_x = actor.rect.centerx + actor.hit_side * actor.flyweight.investigate_distance
        spots = [
            node for node in actor.nav_graph.nodes
            if (node.x - actor.rect.centerx) * actor.hit_side > 0
        ]
        actor.path = []
        if spots:
            spot = min(spots, key=lambda node: abs(node.x - goal_x) + 3 * abs(node.y - actor.rect.bottom))
            actor.path = actor.nav_graph.find_path(actor.rect.midbottom, spot)
        if actor.path:
            actor.wander_timer = actor.flyweight.trip_timeout
        else:
            self._look(actor)

    def _look(self, actor):
        actor.velocity.x = 0
        actor.path.clear()
        actor.facing = actor.hit_side
        actor.wander_timer = actor.flyweight.look_time


class NPCDeadState(State):
    def enter(self, actor):
        super().enter(actor)
        actor.velocity.x = 0
        actor.path.clear()
        actor.dead_timer = 0.0
        actor.set_animation(ANIMATION_DEAD)

    def update(self, actor, dt: float):
        actor.dead_timer += dt
        if actor.dead_timer >= actor.flyweight.respawn_delay:
            actor.respawn()
