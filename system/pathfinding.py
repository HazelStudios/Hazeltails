import heapq
import math
from dataclasses import dataclass
from enum import Enum
from typing import Optional
from settings import FIXED_DT
from system.collider_grid import ColliderGrid
from system.geometry import Rect, Vector2
from system.physics import move_and_collide
from system.settings import (
    COLLISION_CELL_SIZE,
    COLLISION_QUERY_MARGIN,
    GRAVITY,
    MAX_FALL_SPEED,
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
    position: Vector2
    action: PathAction


@dataclass
class SimulatedBody:
    """Stand-in for an entity, used to try a jump or a drop with the real physics"""
    position: Vector2
    velocity: Vector2
    rect: Rect
    on_ground: bool = False


class PlatformNavGraph:

    def __init__(
        self,
        objects: list[WorldObject],
        entity_size: tuple[int, int],
        speed: float,
        jump_speed: float,
        known_jumps: dict[tuple, bool],  # shared by the graphs of a level
    ):
        self.entity_width, self.entity_height = entity_size
        self.speed = speed
        self.jump_speed = jump_speed
        self.known_jumps = known_jumps
        self.objects = objects
        self.grid = ColliderGrid(objects, COLLISION_CELL_SIZE)
        self.ground = [item.rect for item in objects if item.solid]  # walls included
        self.walkable = self._find_walkable()
        self.nodes: list[Vector2] = []
        self.node_platform: list[int] = []
        self.edges: dict[int, list[tuple[int, float, PathAction]]] = {}
        self._build_nodes()
        # Simulating jumps is slow, so it is done while loading instead of on the first chase
        for i in range(len(self.nodes)):
            self._get_edges(i)

    def _find_walkable(self) -> list[Rect]:
        """Stretches of floor where the entity fits, one pixel tall"""
        stretches: list[Rect] = []
        for item in self.objects:
            if item.rect.top > 0:  # the top of the map and the walls beside it are out of reach
                stretches.extend(self._free_stretches(item.rect))

        # Neighbours at the same height are one floor, even if they are different objects
        merged: list[Rect] = []
        for stretch in sorted(stretches, key=lambda rect: (rect.top, rect.left)):
            if merged and merged[-1].top == stretch.top and merged[-1].right >= stretch.left:
                merged[-1] = merged[-1].union(stretch)
            else:
                merged.append(stretch)
        return [stretch for stretch in merged if stretch.width >= self.entity_width]

    def _free_stretches(self, floor: Rect) -> list[Rect]:
        """Parts of the top of floor without ground over them"""
        headroom = Rect(floor.left, floor.top - self.entity_height, floor.width, self.entity_height)
        blockers = sorted((rect for rect in self.ground if rect.colliderect(headroom)), key=lambda rect: rect.left)
        stretches = []
        left = floor.left
        for blocker in blockers:
            if blocker.left > left:
                stretches.append(Rect(left, floor.top, blocker.left - left, 1))
            left = max(left, blocker.right)
        if left < floor.right:
            stretches.append(Rect(left, floor.top, floor.right - left, 1))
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
                self.nodes.append(Vector2(x, plat.top))
                self.node_platform.append(p_idx)

    def _max_travel(self, dy: float, launch_speed: float) -> float:
        """Cheap upper limit of the horizontal distance to a landing dy below the start"""
        flight_time = (launch_speed + math.sqrt(launch_speed ** 2 + 2 * GRAVITY * dy)) / GRAVITY
        return self.speed * flight_time + NAV_WAYPOINT_STEP * NAV_LANDING_TOLERANCE_FACTOR

    def _flight_area(self, start: Vector2, target: Vector2, launch_speed: float) -> Rect:
        """Everything the body can touch before jump simulation ends"""
        jump_height = launch_speed ** 2 / (2 * GRAVITY)
        left = round(min(start.x, target.x)) - self.entity_width
        right = round(max(start.x, target.x)) + self.entity_width
        top = round(start.y - jump_height) - self.entity_height
        bottom = round(max(start.y, target.y) + NAV_FALL_PAST_TARGET_TOLERANCE + MAX_FALL_SPEED * FIXED_DT)
        return Rect(left, top, right - left, bottom - top).grow(COLLISION_QUERY_MARGIN)

    def _can_reach(self, start: Vector2, target: Vector2, launch_speed: float) -> bool:
        """The same jump simulated only once"""
        nearby = self.grid.near(self._flight_area(start, target, launch_speed))
        jump = (start.x, start.y, target.x, target.y, launch_speed, *nearby)
        if jump not in self.known_jumps:
            self.known_jumps[jump] = self._simulate_jump(start, target, launch_speed, nearby)
        return self.known_jumps[jump]

    def _simulate_jump(
        self,
        start: Vector2,
        target: Vector2,
        launch_speed: float,
        objects: list[WorldObject],
    ) -> bool:
        """Try to land on target, steering like PathFollower. A launch speed of 0 walks off the edge"""
        rect = Rect(0, 0, self.entity_width, self.entity_height)
        rect.set_midbottom(round(start.x), round(start.y))
        body = SimulatedBody(Vector2(rect.x, rect.y), Vector2(0, -launch_speed), rect)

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
                    if (valid_left_drop or valid_right_drop) and in_range and self._can_reach(a, b, 0.0):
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
                self._can_reach(Vector2(a.x + offset, a.y), b, self.jump_speed)
                for offset in (-slack, 0, slack)
            ):
                cost = math.hypot(dx, dy * 1.3) + 30.0
                node_edges.append((j, cost, PathAction.JUMP))

        self.edges[i] = node_edges
        return node_edges

    def has_ground_below(self, x: float, y: float) -> bool:
        return any(p.left <= x < p.right and p.top >= y for p in self.walkable)

    def is_blocked(self, rect: Rect) -> bool:
        """True if rect overlaps the ground or a wall, platforms can be walked through"""
        return rect.collideany(self.ground)

    def has_ground_at(self, x: float, y: float) -> bool:
        return any(p.left <= x < p.right and p.top == y for p in self.walkable)

    def get_nearest_node(self, point: Vector2):
        if not self.nodes:
            return None
        return min(
            range(len(self.nodes)),
            key=lambda idx: (self.nodes[idx].x - point.x) ** 2 + ((self.nodes[idx].y - point.y) * 3.0) ** 2,
        )

    def find_path(self, start_pos: tuple[float, float], goal_pos: tuple[float, float], max_range = None):
        start_vec = Vector2(start_pos[0], start_pos[1])
        goal_vec = Vector2(goal_pos[0], goal_pos[1])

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
                    path.append(Waypoint(self.nodes[curr], action))
                    curr = prev
                path.append(Waypoint(self.nodes[start_idx], PathAction.WALK))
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
