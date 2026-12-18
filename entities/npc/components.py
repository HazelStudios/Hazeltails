"""Component pattern: the senses and the path following, kept out of the NPC class"""
from entities.npc.settings import (
    NPC_LAUNCH_TOLERANCE_X,
    NPC_WAYPOINT_TOLERANCE_X,
    NPC_WAYPOINT_TOLERANCE_Y,
)
from system.pathfinding import PathAction, PlatformNavGraph, Waypoint
from system.physics.geometry import Rect, Vector2
from system.settings import NAV_EDGE_WAYPOINT_TOLERANCE_X, NAV_STEER_TOLERANCE_X


class Perception:
    """What an NPC knows about its target: sight, last known spot and hits taken"""

    def __init__(self, owner, targets: list, vision_size: tuple[int, int], obstacles: list[Rect]):
        self.owner = owner
        self.targets = targets  # shared with the scene, which keeps it up to date
        self.target = None
        self.vision_size = vision_size
        self.obstacles = obstacles  # geometry that blocks the line of sight
        self.last_seen = (0, 0)  # where the target last stood in sight
        self.heading_to_last_seen = False
        self.lost_timer: float = 0.0  # time since the target was last seen
        self.hit_side: int = 0  # side the last hit came from, 1 for right and -1 for left
        self.hit_pending = False  # a hit that still has to be investigated

    @property
    def has_target(self) -> bool:
        return self.target is not None and self.target.is_alive

    def vision_rect(self) -> Rect:
        """World rect in front of the owner where it notices its target"""
        width, height = self.vision_size
        rect = Rect(0, 0, width, height)
        rect.set_center(self.owner.rect.centerx, self.owner.rect.centery)
        if self.owner.facing > 0:
            rect.set_left(self.owner.rect.centerx)
        else:
            rect.set_right(self.owner.rect.centerx)
        return rect

    def choose_target(self) -> None:
        """Keep the target while it is in sight, otherwise the nearest one in sight, or the nearest of all"""
        if self.target in self.targets and self.target.is_alive and self.can_see_target():
            return
        living = [target for target in self.targets if target.is_alive]
        visible = [target for target in living if self._sees(target)]
        if visible:
            self.target = min(visible, key=self._distance)
        elif self.target not in living:
            self.target = min(living, key=self._distance, default=None)

    def _distance(self, target) -> float:
        return abs(target.rect.centerx - self.owner.rect.centerx) + abs(target.rect.centery - self.owner.rect.centery)

    def can_see_target(self) -> bool:
        return self.has_target and self._sees(self.target)

    def _sees(self, target) -> bool:
        if not self.vision_rect().colliderect(target.rect):
            return False
        # Seen if its center or its head is not hidden behind the ground
        rect = target.rect
        return self._clear_line(rect.center) or self._clear_line((rect.centerx, rect.top + 1))

    def _clear_line(self, point: tuple[int, int]) -> bool:
        eye = self.owner.rect.center
        return not any(obstacle.collideline(eye, point) for obstacle in self.obstacles)

    def notice_hit(self, side: int):
        self.hit_side = side
        self.hit_pending = True
        self.lost_timer = 0.0

    def remember(self, visible: bool, dt: float):
        """Track where the target was last seen and for how long it has been lost"""
        if visible:
            self.lost_timer = 0.0
            if self.target.on_ground:
                self.last_seen = self.target.rect.midbottom
                self.heading_to_last_seen = True
            return

        self.lost_timer += dt
        if self.heading_to_last_seen and self._owner_is_at(self.last_seen):
            self.heading_to_last_seen = False
            self.lost_timer = 0.0

    def _owner_is_at(self, spot: tuple[int, int]) -> bool:
        x, y = self.owner.rect.midbottom
        return abs(spot[0] - x) <= self.owner.rect.width and abs(spot[1] - y) <= NPC_WAYPOINT_TOLERANCE_Y


class PathFollower:
    """Plans paths on the nav graph and steers its owner along them"""

    def __init__(self, owner, nav_graph: PlatformNavGraph, speed: float, jump_speed: float):
        self.owner = owner
        self.nav_graph = nav_graph
        self.speed = speed
        self.jump_speed = jump_speed
        self.path: list[Waypoint] = []

    def go_to(self, goal, max_range: float | None = None) -> bool:
        """Plan a path from the owner's feet to goal, False if there is none"""
        self.path = self.nav_graph.find_path(self.owner.rect.midbottom, goal, max_range=max_range)
        return bool(self.path)

    def clear(self):
        self.path.clear()

    def follow(self, walk_speed: float | None = None) -> bool:
        """Steer along the current path, True once there is nothing left to follow"""
        owner = self.owner
        if not self.path:
            owner.velocity.x = 0
            return True

        waypoint = self.path[0]
        foot = Vector2(owner.rect.centerx, owner.rect.bottom)

        dx = waypoint.position.x - foot.x
        dy = waypoint.position.y - foot.y

        next_is_edge_action = len(self.path) > 1 and self.path[1].action.is_edge_action
        if next_is_edge_action:
            x_tolerance = NAV_EDGE_WAYPOINT_TOLERANCE_X
        else:
            x_tolerance = NPC_WAYPOINT_TOLERANCE_X

        if waypoint.action.is_edge_action:
            reached = owner.on_ground and abs(dx) <= NPC_LAUNCH_TOLERANCE_X and abs(dy) <= 10
        else:
            reached = abs(dx) <= x_tolerance and abs(dy) <= NPC_WAYPOINT_TOLERANCE_Y

        if reached:
            self.path.pop(0)
            if not self.path:
                owner.velocity.x = 0
                return True
            waypoint = self.path[0]
            dx = waypoint.position.x - foot.x
            dy = waypoint.position.y - foot.y

        walking_off = waypoint.action == PathAction.DROP and owner.on_ground  # keep going until it leaves the edge
        if abs(dx) > NAV_STEER_TOLERANCE_X or walking_off:
            direction = 1 if dx > 0 else -1 if dx < 0 else owner.facing
            slow = walk_speed and owner.on_ground and waypoint.action == PathAction.WALK
            owner.velocity.x = direction * (walk_speed if slow else self.speed)
        else:
            owner.velocity.x = 0

        # walking must never end in a pit
        if waypoint.action == PathAction.WALK and owner.on_ground and owner.velocity.x:
            front = owner.rect.right if owner.velocity.x > 0 else owner.rect.left - 1
            if not self.nav_graph.has_ground_below(front, owner.rect.bottom):
                owner.velocity.x = 0

        if waypoint.action == PathAction.JUMP and owner.on_ground:
            owner.velocity.y = -self.jump_speed
            owner.on_ground = False

        return False
