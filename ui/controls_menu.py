import pygame

from settings import KEY_BINDINGS
from ui.assets import load_image
from ui.panel import build_panel
from ui.settings import (
    MENU_COLUMN_GAP,
    MENU_CONTROLS,
    MENU_PADDING,
    MENU_ROW_HEIGHT,
    MENU_TITLE,
    MENU_TITLE_GAP,
    PANEL_CORNER_SIZE,
    PANEL_PATH,
    UI_FONT_PATH,
    UI_FONT_SIZE,
    UI_TEXT_COLOR,
    UI_TITLE_COLOR,
    ControlEntry,
)


class ControlsMenu:
    """Centered block listing the controls, whoever opens it decides if the game pauses"""

    def __init__(self):
        self.is_open = False
        self.image = self._build_image()

    def draw(self, surface):
        if self.is_open:
            surface.blit(self.image, self.image.get_rect(center=surface.get_rect().center))

    def _build_image(self):
        font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        title = font.render(MENU_TITLE, False, UI_TITLE_COLOR)
        rows = [
            (font.render(entry.label, False, UI_TEXT_COLOR), font.render(self._inputs(entry), False, UI_TEXT_COLOR))
            for entry in MENU_CONTROLS
        ]
        label_width = max(label.get_width() for label, _ in rows)
        inputs_width = max(inputs.get_width() for _, inputs in rows)
        width = 2 * MENU_PADDING + label_width + MENU_COLUMN_GAP + inputs_width
        rows_top = MENU_PADDING + title.get_height() + MENU_TITLE_GAP
        # The last row only needs the height of its text
        height = rows_top + (len(rows) - 1) * MENU_ROW_HEIGHT + font.get_height() + MENU_PADDING

        image = build_panel(load_image(PANEL_PATH), (width, height), PANEL_CORNER_SIZE)
        image.blit(title, title.get_rect(midtop=(width // 2, MENU_PADDING)))
        for index, (label, inputs) in enumerate(rows):
            y = rows_top + index * MENU_ROW_HEIGHT
            image.blit(label, (MENU_PADDING, y))
            image.blit(inputs, (MENU_PADDING + label_width + MENU_COLUMN_GAP, y))
        return image

    def _inputs(self, entry: ControlEntry) -> str:
        keys = [pygame.key.name(key) for action in (entry.action, *entry.extra_actions) for key in KEY_BINDINGS[action]]
        return "/".join([*keys, *entry.extra_inputs]) or "-"
