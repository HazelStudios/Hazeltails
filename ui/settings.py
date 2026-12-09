from dataclasses import dataclass

from entities.player.constants import ACTION_JUMP
from settings import ASSETS_DIR

# Distances in art pixels, each one covers UI_SCALE x UI_SCALE screen pixels
UI_SCALE = 2

UI_FONT_PATH = ASSETS_DIR / "fonts" / "PressStart2P-Regular.ttf"
UI_FONT_SIZE = 8  # native size of the font, use only multiples of it
HEART_ICON_PATH = ASSETS_DIR / "ui" / "heart.png"  # grayscale, tinted with the health color
HAZELNUT_ICON_PATH = ASSETS_DIR / "ui" / "hazelnut.png"
PANEL_PATH = ASSETS_DIR / "ui" / "panel.png"

UI_OUTLINE_COLOR = (24, 20, 37)
UI_TEXT_COLOR = (234, 212, 170)
UI_TITLE_COLOR = (254, 174, 52)
UI_DISABLED_COLOR = (110, 98, 90)

# HUD
HUD_POSITION = (8, 8)
HUD_ROW_GAP = 2
HUD_ICON_OVERLAP = 8  # how far each bar starts behind its icon
HUD_HEALTH_COLOR = (228, 59, 68)
HUD_AMMO_COLOR = (184, 111, 80)
HUD_HEALTH_BAR_HEIGHT = 10
HUD_HEALTH_SEGMENT_WIDTH = 10
HUD_AMMO_BAR_HEIGHT = 7
HUD_AMMO_SEGMENT_WIDTH = 5
BAR_EMPTY_COLOR = (58, 68, 102)
BAR_HIGHLIGHT_STRENGTH = 0.4  # 0 keeps the fill color, 1 is white
BAR_SHADOW_STRENGTH = 0.3  # 0 keeps the fill color, 1 is black

# Controls menu
MENU_PAUSES_GAME = True
MENU_TITLE = "Controls"
PANEL_CORNER_SIZE = 16
MENU_PADDING = 18
MENU_ROW_HEIGHT = 13
MENU_TITLE_GAP = 8
MENU_COLUMN_GAP = 16

# Menu screens
MENU_ITEM_HEIGHT = 16
MENU_MARKER = ">"
MENU_MARKER_GAP = 6  # between the marker of the selected item and its label
MENU_MIN_WIDTH = 120
MENU_BELOW_TITLE_OFFSET = 22  # how far the main menu moves down to make room for the game title
GAME_TITLE_FONT_SIZE = 2 * UI_FONT_SIZE
GAME_TITLE_TOP = 40


@dataclass(frozen=True)
class ControlEntry:
    action: str  # key of KEY_BINDINGS
    label: str
    extra_inputs: tuple[str, ...] = ()  # inputs that are not in KEY_BINDINGS
    extra_actions: tuple[str, ...] = ()  # other keys of KEY_BINDINGS that do the same


MENU_CONTROLS = [
    ControlEntry("move_left", "Move left"),
    ControlEntry("move_right", "Move right"),
    ControlEntry(ACTION_JUMP, "Jump"),
    ControlEntry("shoot", "Shoot", ("mouse1",)),
    ControlEntry("melee_attack", "Melee", ("mouse2",)),
    ControlEntry("toggle_vision", "NPC vision"),
    ControlEntry("pause", "Menu", extra_actions=("menu_back",)),
    ControlEntry("restart", "Restart"),
    ControlEntry("exit_to_menu", "Main menu"),
]
