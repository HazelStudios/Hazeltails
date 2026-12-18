import math
from dataclasses import dataclass


@dataclass
class Vector2:
    """Point or speed, with decimals"""
    x: float = 0.0
    y: float = 0.0

    def update(self, x, y):
        self.x = x
        self.y = y

    def distance_to(self, other: "Vector2") -> float:
        return math.hypot(other.x - self.x, other.y - self.y)


@dataclass
class Rect:
    """Box in whole pixels."""
    x: int
    y: int
    width: int
    height: int

    @property
    def rect(self) -> tuple[int, int, int, int]:
        """pygame looks for this name when it is asked to draw the box"""
        return self.x, self.y, self.width, self.height

    @property
    def left(self):
        return self.x

    @property
    def right(self):
        return self.x + self.width

    @property
    def top(self):
        return self.y

    @property
    def bottom(self):
        return self.y + self.height

    @property
    def centerx(self):
        return self.x + self.width // 2

    @property
    def centery(self):
        return self.y + self.height // 2

    @property
    def center(self):
        return self.centerx, self.centery

    @property
    def midbottom(self):
        return self.centerx, self.bottom

    @property
    def size(self):
        return self.width, self.height

    def set_left(self, value):
        self.x = value

    def set_right(self, value):
        self.x = value - self.width

    def set_top(self, value):
        self.y = value

    def set_bottom(self, value):
        self.y = value - self.height

    def set_center(self, x, y):
        self.x = x - self.width // 2
        self.y = y - self.height // 2

    def set_midbottom(self, x, y):
        self.x = x - self.width // 2
        self.y = y - self.height

    def move(self, dx, dy) -> "Rect":
        return Rect(self.x + dx, self.y + dy, self.width, self.height)

    def grow(self, margin) -> "Rect":
        """The same box with a margin on every side"""
        return Rect(self.x - margin, self.y - margin, self.width + 2 * margin, self.height + 2 * margin)

    def union(self, other: "Rect") -> "Rect":
        """Smallest box with both inside"""
        left, top = min(self.left, other.left), min(self.top, other.top)
        right, bottom = max(self.right, other.right), max(self.bottom, other.bottom)
        return Rect(left, top, right - left, bottom - top)

    def collidepoint(self, x: float, y: float) -> bool:
        return self.left <= x < self.right and self.top <= y < self.bottom

    def colliderect(self, other: "Rect") -> bool:
        """Boxes that only touch do not collide"""
        return (
            self.x < other.x + other.width
            and other.x < self.x + self.width
            and self.y < other.y + other.height
            and other.y < self.y + self.height
        )

    def collideany(self, others: list["Rect"]) -> bool:
        return any(self.colliderect(other) for other in others)

    def collideline(self, start: tuple[int, int], end: tuple[int, int]) -> bool:
        """True if the line crosses the box: it passes near it and leaves corners on both sides"""
        (x1, y1), (x2, y2) = start, end
        around_line = Rect(min(x1, x2), min(y1, y2), abs(x2 - x1) + 1, abs(y2 - y1) + 1)
        if not self.colliderect(around_line):
            return False
        right, bottom = self.right - 1, self.bottom - 1  # last pixels inside
        corners = [(self.left, self.top), (right, self.top), (self.left, bottom), (right, bottom)]
        sides = [side_of_line(start, end, corner) for corner in corners]
        return min(sides) <= 0 <= max(sides)


def side_of_line(start: tuple[int, int], end: tuple[int, int], point: tuple[int, int]) -> int:
    """Positive on one side of the line, negative on the other and 0 on top of it"""
    return (end[0] - start[0]) * (point[1] - start[1]) - (end[1] - start[1]) * (point[0] - start[0])
