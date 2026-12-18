import pygame

from settings import KEY_BINDINGS
from ui.settings import (
    MENU_BUTTON_GAP,
    MENU_BUTTON_LABEL,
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
from ui.widgets.assets import load_image
from ui.widgets.menu import Menu, MenuItem
from ui.widgets.panel import build_panel
from ui.widgets.text import shadowed_text


class PauseMenu:
    """Centered block with the controls and a button, whoever opens it decides if the game pauses"""

    def __init__(self):
        self.is_open = False
        self.image = self._build_image()

    def draw(self, surface):
        if self.is_open:
            surface.blit(self.image, self.image.get_rect(center=surface.get_rect().center))

    def _build_image(self):
        font = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)
        title = shadowed_text(font, MENU_TITLE, UI_TITLE_COLOR)
        rows = [
            (font.render(entry.label, False, UI_TEXT_COLOR), font.render(self._inputs(entry), False, UI_TEXT_COLOR))
            for entry in MENU_CONTROLS
        ]
        label_width = max(label.get_width() for label, _ in rows)
        inputs_width = max(inputs.get_width() for _, inputs in rows)
        button = Menu(MENU_TITLE, [MenuItem(MENU_BUTTON_LABEL)])  # the only item, so it is always selected
        width = 2 * MENU_PADDING + max(label_width + MENU_COLUMN_GAP + inputs_width, button.width)
        rows_top = MENU_PADDING + title.get_height() + MENU_TITLE_GAP
        # The last row only needs the height of its text
        button_top = rows_top + (len(rows) - 1) * MENU_ROW_HEIGHT + font.get_height() + MENU_BUTTON_GAP
        height = button_top + button.height + MENU_PADDING

        image = build_panel(load_image(PANEL_PATH), (width, height), PANEL_CORNER_SIZE)
        image.blit(title, title.get_rect(midtop=(width // 2, MENU_PADDING)))
        for index, (label, inputs) in enumerate(rows):
            y = rows_top + index * MENU_ROW_HEIGHT
            image.blit(label, (MENU_PADDING, y))
            image.blit(inputs, inputs.get_rect(topright=(width - MENU_PADDING, y)))
        button.draw(image, width // 2, button_top)
        return image

    def _inputs(self, entry: ControlEntry) -> str:
        keys = [key for action in (entry.action, *entry.extra_actions) for key in KEY_BINDINGS[action]]
        return "/".join(keys).upper() or "-"
