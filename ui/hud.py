from system.palette import tint_grays
from ui.assets import load_image
from ui.segmented_bar import BarStyle, SegmentedBar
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


class PlayerHUD:
    """Health and ammo of one player, each player gets its own instance"""

    def __init__(self, position=HUD_POSITION, health_color=HUD_HEALTH_COLOR, ammo_icon_path=HAZELNUT_ICON_PATH):
        self.position = position
        self.heart = tint_grays(load_image(HEART_ICON_PATH), health_color)
        self.ammo_icon = load_image(ammo_icon_path)
        self.health_bar = SegmentedBar(BarStyle(health_color, HUD_HEALTH_BAR_HEIGHT, HUD_HEALTH_SEGMENT_WIDTH, HUD_ICON_OVERLAP))
        self.ammo_bar = SegmentedBar(BarStyle(HUD_AMMO_COLOR, HUD_AMMO_BAR_HEIGHT, HUD_AMMO_SEGMENT_WIDTH, HUD_ICON_OVERLAP))

    def draw(self, surface, player):
        x, y = self.position
        health = player.health
        area = self._draw_row(surface, (x, y), self.heart, self.health_bar, health.current, health.maximum)
        ammo = player.weapon.ammo
        if ammo is not None:
            y += self.heart.get_height() + HUD_ROW_GAP
            area = area.union(self._draw_row(surface, (x, y), self.ammo_icon, self.ammo_bar, ammo.current, ammo.capacity))
        return area

    def _draw_row(self, surface, position, icon, bar: SegmentedBar, current, maximum):
        icon_rect = icon.get_rect(topleft=position)
        bar_top = icon_rect.centery - bar.style.height // 2
        bar_rect = bar.draw(surface, (icon_rect.right - bar.style.lead, bar_top), current, maximum)
        surface.blit(icon, icon_rect)
        return icon_rect.union(bar_rect)
