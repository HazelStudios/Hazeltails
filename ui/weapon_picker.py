import pygame

from entities.player.weapons import PLAYER_WEAPONS, Loadout, WeaponEntry
from settings import KEY_BINDINGS
from ui.assets import load_image
from ui.settings import (
    PICKER_BORDER,
    PICKER_BORDER_COLOR,
    PICKER_HINT,
    PICKER_HINT_COLOR,
    PICKER_MARGIN,
    PICKER_PADDING,
    PICKER_PLATE_COLOR,
    PICKER_SELECTED_BORDER,
    PICKER_SLOT_COLOR,
    PICKER_SLOT_GAP,
    PICKER_SLOT_SIZE,
    PICKER_TEXT_GAP,
    PICKER_UNAVAILABLE_ALPHA,
    PICKER_UNAVAILABLE_MARK,
    UI_DISABLED_COLOR,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
)
from ui.text import shadowed_text


class WeaponPicker:
    """Weapon slots in the bottom right corner, with the name of the chosen one and the key that changes it"""

    def __init__(self, loadout: Loadout):
        self.loadout = loadout
        self.font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        self.slots = [self._build_slot(entry, selected=False) for entry in PLAYER_WEAPONS]
        self.selected_slots = [self._build_slot(entry, selected=True) for entry in PLAYER_WEAPONS]
        keys = "/".join(pygame.key.name(key).upper() for key in KEY_BINDINGS["change_weapon"])
        self.hint = shadowed_text(self.font, f"{keys}: {PICKER_HINT}", PICKER_HINT_COLOR)
        self.name = None
        self.name_index = None

    def draw(self, surface: pygame.Surface) -> None:
        if self.name_index != self.loadout.index:
            self.name_index = self.loadout.index
            self.name = shadowed_text(self.font, self.loadout.weapon.name, UI_TEXT_COLOR)
        right = surface.get_width() - PICKER_MARGIN - PICKER_PADDING
        row = pygame.Rect(0, 0, len(self.slots) * (PICKER_SLOT_SIZE + PICKER_SLOT_GAP) - PICKER_SLOT_GAP, PICKER_SLOT_SIZE)
        row.bottomright = (right, surface.get_height() - PICKER_MARGIN - PICKER_PADDING)
        name_rect = self.name.get_rect(bottomright=(right, row.top - PICKER_TEXT_GAP))
        hint_rect = self.hint.get_rect(bottomright=(right, name_rect.top - PICKER_TEXT_GAP))
        plate = row.unionall([name_rect, hint_rect]).inflate(2 * PICKER_PADDING, 2 * PICKER_PADDING)
        pygame.draw.rect(surface, PICKER_PLATE_COLOR, plate)

        for index, slot in enumerate(self.slots):
            image = self.selected_slots[index] if index == self.loadout.index else slot
            surface.blit(image, (row.left + index * (PICKER_SLOT_SIZE + PICKER_SLOT_GAP), row.top))
        surface.blit(self.name, name_rect)
        surface.blit(self.hint, hint_rect)

    def _build_slot(self, entry: WeaponEntry, selected: bool) -> pygame.Surface:
        slot = pygame.Surface((PICKER_SLOT_SIZE, PICKER_SLOT_SIZE), pygame.SRCALPHA)
        area = slot.get_rect()
        slot.fill(PICKER_SLOT_COLOR if entry.available else (*PICKER_SLOT_COLOR, PICKER_UNAVAILABLE_ALPHA))
        if entry.available and entry.icon is not None:
            icon = load_image(entry.icon)
        else:
            icon = self.font.render(PICKER_UNAVAILABLE_MARK, False, UI_DISABLED_COLOR)
        slot.blit(icon, icon.get_rect(center=area.center))
        color, border = (UI_TITLE_COLOR, PICKER_SELECTED_BORDER) if selected else (PICKER_BORDER_COLOR, PICKER_BORDER)
        pygame.draw.rect(slot, color, area, border)
        return slot
