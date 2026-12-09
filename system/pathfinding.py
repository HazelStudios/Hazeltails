import heapq
import math
from dataclasses import dataclass
from enum import Enum
from typing import Optional
import pygame
from settings import FIXED_DT
from system.physics import move_and_collide
from system.settings import (
    GRAVITY,
    NAV_FALL_PAST_TARGET_TOLERANCE,
    NAV_LANDING_TOLERANCE_FACTOR,
    NAV_LEVEL_TOLERANCE_Y,
    NAV_MAX_DROP_X,
    NAV_MAX_FLIGHT_TIME,
    NAV_MAX_REACH_X,
    NAV_EDGE_WAYPOINT_TOLERANCE_X,
    NAV_STEER_TOLERANCE_X,
    NAV_WAYPOINT_STEP,
)
from world.objects import WorldObject


class PathAction(Enum):
    WALK = "walk"
    JUMP = "jump"
    DROP = "drop"

    @property
    def is_edge_action(self) -> bool:
        return self in (PathAction.JUMP, PathAction.DROP)


@dataclass
class Waypoint:
    position: pygame.Vector2
    action: PathAction


@dataclass
class SimulatedBody:
    """Stand-in for an entity, used to try a jump or a drop with the real physics"""
    position: pygame.Vector2
    velocity: pygame.Vector2
    rect: pygame.Rect
    on_ground: bool = False


class PlatformNavGraph:

    def __init__(
        self,
        objects: list[WorldObject],
        entity_size: tuple[int, int],
        speed: float,
        jump_speed: float,
    ):
        self.entity_width, self.entity_height = entity_size
        self.speed = speed
        self.jump_speed = jump_speed
        self.objects = objects
        self.ground = [item.rect for item in objects if item.solid]  # walls included
        self.walkable = self._find_walkable()
        self.nodes: list[pygame.Vector2] = []
        self.node_platform: list[int] = []
        self.edges: dict[int, list[tuple[int, float, PathAction]]] = {}
        self._build_nodes()
        # Simulating jumps is slow, so it is done while loading instead of on the first chase
        for i in range(len(self.nodes)):
            self._get_edges(i)

    def _find_walkable(self) -> list[pygame.Rect]:
        """Stretches of floor where the entity fits, one pixel tall"""
        stretches: list[pygame.Rect] = []
        for item in self.objects:
            if item.rect.top > 0:  # the top of the map and the walls beside it are out of reach
                stretches.extend(self._free_stretches(item.rect))

        # Neighbours at the same height are one floor, even if they are different objects
        merged: list[pygame.Rect] = []
        for stretch in sorted(stretches, key=lambda rect: (rect.top, rect.left)):
            if merged and merged[-1].top == stretch.top and merged[-1].right >= stretch.left:
                merged[-1].union_ip(stretch)
            else:
                merged.append(stretch)
        return [stretch for stretch in merged if stretch.width >= self.entity_width]

    def _free_stretches(self, floor: pygame.Rect) -> list[pygame.Rect]:
        """Parts of the top of floor without ground over them"""
        headroom = pygame.Rect(floor.left, floor.top - self.entity_height, floor.width, self.entity_height)
        blockers = sorted((rect for rect in self.ground if rect.colliderect(headroom)), key=lambda rect: rect.left)
        stretches = []
        left = floor.left
        for blocker in blockers:
            if blocker.left > left:
                stretches.append(pygame.Rect(left, floor.top, blocker.left - left, 1))
            left = max(left, blocker.right)
        if left < floor.right:
            stretches.append(pygame.Rect(left, floor.top, floor.right - left, 1))
        return stretches

    def _build_nodes(self):
        half_w = self.entity_width // 2

        for p_idx, plat in enumerate(self.walkable):
            start_x = plat.left + half_w
            end_x = plat.right - half_w
            if start_x >= end_x:
                xs = [plat.centerx]
            else:
                xs = list(range(start_x, end_x + 1, NAV_WAYPOINT_STEP))
                if xs[-1] != end_x:
                    xs.append(end_x)

            for x in xs:
                self.nodes.append(pygame.Vector2(x, plat.top))
                self.node_platform.append(p_idx)

    def _max_travel(self, dy: float, launch_speed: float) -> float:
        """Cheap upper limit of the horizontal distance to a landing dy below the start"""
        flight_time = (launch_speed + math.sqrt(launch_speed ** 2 + 2 * GRAVITY * dy)) / GRAVITY
        return self.speed * flight_time + NAV_WAYPOINT_STEP * NAV_LANDING_TOLERANCE_FACTOR

    def _can_reach(
        self,
        start: pygame.Vector2,
        target: pygame.Vector2,
        launch_speed: float,
        objects: list[WorldObject],
    ) -> bool:
        """Try to land on target, steering like PathFollower. A launch speed of 0 walks off the edge"""
        rect = pygame.Rect((0, 0), (self.entity_width, self.entity_height))
        rect.midbottom = (round(start.x), round(start.y))
        body = SimulatedBody(pygame.Vector2(rect.topleft), pygame.Vector2(0, -launch_speed), rect)

        direction = math.copysign(1.0, target.x - start.x)
        airborne = False
        for _ in range(int(NAV_MAX_FLIGHT_TIME / FIXED_DT)):
            walking_off = launch_speed == 0 and not airborne
            if walking_off:
                body.velocity.x = direction * self.speed
            else:
                dx = target.x - body.rect.centerx
                body.velocity.x = math.copysign(self.speed, dx) if abs(dx) > NAV_STEER_TOLERANCE_X else 0.0
            move_and_collide(body, FIXED_DT, objects)

            if not body.on_ground:
                airborne = True
            elif airborne or body.velocity.x == 0:  # landed, or stuck before reaching the edge
                landing_tolerance = NAV_WAYPOINT_STEP * NAV_LANDING_TOLERANCE_FACTOR
                return body.rect.bottom == target.y and abs(body.rect.centerx - target.x) <= landing_tolerance

            if body.velocity.y > 0 and body.rect.bottom > target.y + NAV_FALL_PAST_TARGET_TOLERANCE:
                return False

        return False

    def _get_edges(self, i: int):
        if i in self.edges:
            return self.edges[i]

        a = self.nodes[i]
        half_w = self.entity_width // 2
        plat_a = self.walkable[self.node_platform[i]]
        is_left_edge_a = abs(a.x - (plat_a.left + half_w)) <= 4
        is_right_edge_a = abs(a.x - (plat_a.right - half_w)) <= 4
        is_edge_a = is_left_edge_a or is_right_edge_a

        # Filter only objects within jump reach so simulation stays fast on huge maps
        reach_margin = NAV_MAX_REACH_X + self.entity_width
        nearby = [
            item for item in self.objects
            if item.rect.right >= a.x - reach_margin and item.rect.left <= a.x + reach_margin
        ]

        node_edges: list[tuple[int, float, PathAction]] = []

        for j, b in enumerate(self.nodes):
            if i == j:
                continue

            dx = abs(a.x - b.x)
            if dx > NAV_MAX_REACH_X:
                continue

            dy = b.y - a.y

            # Walk along the same platform
            if self.node_platform[i] == self.node_platform[j]:
                if dx <= NAV_WAYPOINT_STEP * 1.25:
                    node_edges.append((j, dx, PathAction.WALK))
                continue

            # Drop down from an elevated platform's left or right edge
            if dy > NAV_LEVEL_TOLERANCE_Y:
                if is_edge_a and dx <= NAV_MAX_DROP_X:
                    drop_clearance = half_w
                    valid_left_drop = is_left_edge_a and b.x <= (plat_a.left - drop_clearance)
                    valid_right_drop = is_right_edge_a and b.x >= (plat_a.right + drop_clearance)
                    in_range = dx <= self._max_travel(dy, 0.0)
                    if (valid_left_drop or valid_right_drop) and in_range and self._can_reach(a, b, 0.0, nearby):
                        node_edges.append((j, a.distance_to(b) + 15.0, PathAction.DROP))
                continue

            # Jump across a gap or up onto a higher platform
            if abs(dy) <= NAV_LEVEL_TOLERANCE_Y and not is_edge_a:
                continue

            # Check impossible jump heights and lengths before simulating
            if -dy > self.jump_speed ** 2 / (2 * GRAVITY) or dx > self._max_travel(dy, self.jump_speed):
                continue

            slack = NAV_EDGE_WAYPOINT_TOLERANCE_X
            if all(
                self._can_reach(a + (offset, 0), b, self.jump_speed, nearby)
                for offset in (-slack, 0, slack)
            ):
                cost = math.hypot(dx, dy * 1.3) + 30.0
                node_edges.append((j, cost, PathAction.JUMP))

        self.edges[i] = node_edges
        return node_edges

    def has_ground_below(self, x: float, y: float) -> bool:
        return any(p.left <= x < p.right and p.top >= y for p in self.walkable)

    def is_blocked(self, rect: pygame.Rect) -> bool:
        """True if rect overlaps the ground or a wall, platforms can be walked through"""
        return rect.collidelist(self.ground) != -1

    def has_ground_at(self, x: float, y: float) -> bool:
        return any(p.left <= x < p.right and p.top == y for p in self.walkable)

    def get_nearest_node(self, point):
        if not self.nodes:
            return None
        p = pygame.Vector2(point)
        return min(
            range(len(self.nodes)),
            key=lambda idx: (self.nodes[idx].x - p.x) ** 2 + ((self.nodes[idx].y - p.y) * 3.0) ** 2,
        )

    def find_path(self, start_pos: pygame.Vector2, goal_pos: pygame.Vector2, max_range = None):
        start_vec = pygame.Vector2(start_pos)
        goal_vec = pygame.Vector2(goal_pos)

        if max_range is not None:
            if start_vec.distance_to(goal_vec) > max_range:
                return []

        start_idx = self.get_nearest_node(start_vec)
        goal_idx = self.get_nearest_node(goal_vec)
        if start_idx is None or goal_idx is None:
            return []

        if start_idx == goal_idx:
            return [Waypoint(goal_vec, PathAction.WALK)]

        open_heap: list[tuple[float, int]] = [(0.0, start_idx)]
        came_from: dict[int, tuple[int, PathAction]] = {}
        g_score: dict[int, float] = {start_idx: 0.0}

        goal_node = self.nodes[goal_idx]

        while open_heap:
            _, current = heapq.heappop(open_heap)

            if current == goal_idx:
                path: list[Waypoint] = []
                curr = current
                while curr in came_from:
                    prev, action = came_from[curr]
                    path.append(Waypoint(self.nodes[curr].copy(), action))
                    curr = prev
                path.append(Waypoint(self.nodes[start_idx].copy(), PathAction.WALK))
                path.reverse()
                path.append(Waypoint(goal_vec, PathAction.WALK))

                # Remove the first waypoint if it is in the same direction as the next one to avoid unnecessary backtracking
                if len(path) > 1 and path[1].action == PathAction.WALK:
                    to_next = path[1].position.x - start_vec.x
                    from_start = start_vec.x - path[0].position.x
                    if (to_next > 0 and from_start > 0) or (to_next < 0 and from_start < 0):
                        path.pop(0)

                return path

            for neighbor, weight, action in self._get_edges(current):
                tentative_g = g_score[current] + weight
                if tentative_g < g_score.get(neighbor, float("inf")):
                    came_from[neighbor] = (current, action)
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self.nodes[neighbor].distance_to(goal_node)
                    heapq.heappush(open_heap, (f_score, neighbor))

        return []
