from scenes.level.level_view import PlayerStatus
from system.graphics.palette import tint_grays
from ui.settings import (
    HAZELNUT_ICON_PATH,
    HEART_ICON_PATH,
    HUD_AMMO_BAR_HEIGHT,
    HUD_AMMO_COLOR,
    HUD_AMMO_SEGMENT_WIDTH,
    HUD_HEALTH_BAR_HEIGHT,
    HUD_HEALTH_COLOR,
    HUD_HEALTH_SEGMENT_WIDTH,
    HUD_ICON_OVERLAP,
    HUD_POSITION,
    HUD_ROW_GAP,
)
from ui.widgets.assets import load_image
from ui.widgets.segmented_bar import BarStyle, SegmentedBar


class PlayerHUD:
    """Health and ammo of one player, each player gets its own instance"""

    def __init__(
        self,
        position=HUD_POSITION,
        health_color=HUD_HEALTH_COLOR,
        ammo_icon_path=HAZELNUT_ICON_PATH,
        align_right: bool = False,  # position is then from the top right corner
    ):
        self.position = position
        self.align_right = align_right
        self.heart = tint_grays(load_image(HEART_ICON_PATH), health_color)
        self.ammo_icon = load_image(ammo_icon_path)
        self.health_bar = SegmentedBar(BarStyle(health_color, HUD_HEALTH_BAR_HEIGHT, HUD_HEALTH_SEGMENT_WIDTH, HUD_ICON_OVERLAP))
        self.ammo_bar = SegmentedBar(BarStyle(HUD_AMMO_COLOR, HUD_AMMO_BAR_HEIGHT, HUD_AMMO_SEGMENT_WIDTH, HUD_ICON_OVERLAP))

    def draw(self, surface, status: PlayerStatus):
        x, y = self.position
        if self.align_right:
            width = self._row_width(self.heart, self.health_bar, status.max_health)
            if status.ammo is not None:
                width = max(width, self._row_width(self.ammo_icon, self.ammo_bar, status.ammo_capacity))
            x = surface.get_width() - x - width
        area = self._draw_row(surface, (x, y), self.heart, self.health_bar, status.health, status.max_health)
        if status.ammo is not None:
            y += self.heart.get_height() + HUD_ROW_GAP
            row = self._draw_row(surface, (x, y), self.ammo_icon, self.ammo_bar, status.ammo, status.ammo_capacity)
            area = area.union(row)
        return area

    def _row_width(self, icon, bar: SegmentedBar, maximum) -> int:
        return icon.get_width() - bar.style.lead + bar.width(maximum)

    def _draw_row(self, surface, position, icon, bar: SegmentedBar, current, maximum):
        icon_rect = icon.get_rect(topleft=position)
        bar_top = icon_rect.centery - bar.style.height // 2
        bar_rect = bar.draw(surface, (icon_rect.right - bar.style.lead, bar_top), current, maximum)
        surface.blit(icon, icon_rect)
        return icon_rect.union(bar_rect)
