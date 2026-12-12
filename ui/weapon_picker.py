import pygame

from entities.player.weapons import PLAYER_WEAPONS, Loadout, WeaponEntry
from settings import KEY_BINDINGS
from ui.assets import load_image
from ui.settings import (
    PICKER_BORDER,
    PICKER_BORDER_COLOR,
    PICKER_HINT_COLOR,
    PICKER_MARGIN,
    PICKER_SLOT_COLOR,
    PICKER_SLOT_GAP,
    PICKER_SLOT_SIZE,
    PICKER_TEXT_GAP,
    PICKER_UNAVAILABLE_ALPHA,
    PICKER_UNAVAILABLE_MARK,
    UI_DISABLED_COLOR,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_TITLE_COLOR,
)
from ui.text import shadowed_text


class WeaponPicker:
    """Weapon slots in the bottom right corner, with the key that changes weapon beside them"""

    def __init__(self, loadout: Loadout):
        self.loadout = loadout
        self.font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        self.slots = [self._build_slot(entry, selected=False) for entry in PLAYER_WEAPONS]
        self.selected_slots = [self._build_slot(entry, selected=True) for entry in PLAYER_WEAPONS]
        keys = "/".join(pygame.key.name(key).upper() for key in KEY_BINDINGS["change_weapon"])
        self.hint = shadowed_text(self.font, keys, PICKER_HINT_COLOR)

    def draw(self, surface: pygame.Surface) -> None:
        row = pygame.Rect(0, 0, len(self.slots) * (PICKER_SLOT_SIZE + PICKER_SLOT_GAP) - PICKER_SLOT_GAP, PICKER_SLOT_SIZE)
        row.bottomright = (surface.get_width() - PICKER_MARGIN, surface.get_height() - PICKER_MARGIN)
        for index, slot in enumerate(self.slots):
            image = self.selected_slots[index] if index == self.loadout.index else slot
            surface.blit(image, (row.left + index * (PICKER_SLOT_SIZE + PICKER_SLOT_GAP), row.top))
        surface.blit(self.hint, self.hint.get_rect(midright=(row.left - PICKER_TEXT_GAP, row.centery)))

    def _build_slot(self, entry: WeaponEntry, selected: bool) -> pygame.Surface:
        slot = pygame.Surface((PICKER_SLOT_SIZE, PICKER_SLOT_SIZE), pygame.SRCALPHA)
        area = slot.get_rect()
        slot.fill(PICKER_SLOT_COLOR if entry.available else (*PICKER_SLOT_COLOR, PICKER_UNAVAILABLE_ALPHA))
        if entry.available and entry.icon is not None:
            icon = load_image(entry.icon)
        else:
            icon = self.font.render(PICKER_UNAVAILABLE_MARK, False, UI_DISABLED_COLOR)
        slot.blit(icon, icon.get_rect(center=area.center))
        color = UI_TITLE_COLOR if selected else PICKER_BORDER_COLOR
        pygame.draw.rect(slot, color, area, PICKER_BORDER)
        return slot
