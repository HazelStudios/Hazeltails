import math
from dataclasses import dataclass
import pygame
from ui.settings import BAR_EMPTY_COLOR, BAR_HIGHLIGHT_STRENGTH, BAR_SHADOW_STRENGTH, UI_OUTLINE_COLOR

@dataclass(frozen=True)
class BarStyle:
    color: tuple[int, int, int]
    height: int
    segment_width: int
    lead: int = 0  # extra width of the first segment, hidden behind the icon

class SegmentedBar:
    """Bar with one segment per point, it grows with the maximum"""

    def __init__(self, style: BarStyle):
        self.style = style
        color = pygame.Color(style.color)
        self.highlight = color.lerp((255, 255, 255), BAR_HIGHLIGHT_STRENGTH)
        self.shadow = color.lerp((0, 0, 0), BAR_SHADOW_STRENGTH)

    def width(self, maximum) -> int:
        return 1 + self.style.lead + math.ceil(maximum) * (self.style.segment_width + 1)

    def draw(self, surface, position, current, maximum):
        style = self.style
        x, y = position
        segments = math.ceil(maximum)
        filled = math.ceil(current)
        frame = pygame.Rect(x, y, self.width(maximum), style.height)
        pygame.draw.rect(surface, UI_OUTLINE_COLOR, frame, border_top_right_radius=3, border_bottom_right_radius=3)
        # The gaps between segments show the frame, which makes the dividers
        left = x + 1
        for index in range(segments):
            width = style.segment_width + (style.lead if index == 0 else 0)
            segment = pygame.Rect(left, y + 1, width, style.height - 2)
            radius = 2 if index == segments - 1 else 0
            self._draw_segment(surface, segment, index < filled, radius)
            left = segment.right + 1
        return frame

    def _draw_segment(self, surface, rect, is_filled, radius):
        color = self.style.color if is_filled else BAR_EMPTY_COLOR
        pygame.draw.rect(surface, color, rect, border_top_right_radius=radius, border_bottom_right_radius=radius)
        if is_filled:
            width = rect.width - radius
            surface.fill(self.highlight, (rect.left, rect.top, width, 1))
            surface.fill(self.shadow, (rect.left, rect.bottom - 1, width, 1))
