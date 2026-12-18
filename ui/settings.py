from dataclasses import dataclass

from constants import PLAYER_DEAD, PLAYER_FINISHED, PLAYER_GONE
from entities.player.settings import PLAYER_COLOR
from settings import ASSETS_DIR

# Distances in art pixels, each one covers UI_SCALE x UI_SCALE screen pixels
UI_SCALE = 2

UI_FONT_PATH = ASSETS_DIR / "fonts" / "PressStart2P-Regular.ttf"
UI_FONT_SIZE = 8  # native size of the font, use only multiples of it
HEART_ICON_PATH = ASSETS_DIR / "ui" / "heart.png"  # neutral grays take the health color
HAZELNUT_ICON_PATH = ASSETS_DIR / "ui" / "hazelnut.png"
WINDOW_ICON_SCALE = 4
PANEL_PATH = ASSETS_DIR / "ui" / "panel.png"
MENU_BACKGROUND_PATH = ASSETS_DIR / "ui" / "menu_background.png"

UI_OUTLINE_COLOR = (24, 20, 37)
UI_TEXT_COLOR = (234, 212, 170)
UI_TITLE_COLOR = (254, 174, 52)
UI_DISABLED_COLOR = (90, 105, 136)
UI_SHADOW_OFFSET = 1  # art pixels

# HUD
HUD_POSITION = (8, 8)
HUD_ALIGN_RIGHT = (False, True)  # per player, True puts the HUD at the top right corner
HUD_ROW_GAP = 2
HUD_ICON_OVERLAP = 8  # how far each bar starts behind its icon
HUD_HEALTH_COLOR = PLAYER_COLOR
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
MENU_TITLE_GAP = 14
MENU_COLUMN_GAP = 16
MENU_BUTTON_LABEL = "Return to Menu"
MENU_BUTTON_GAP = 14

# Menu screens
MENU_ITEM_HEIGHT = 16
MENU_MARKER_LEFT = ">"
MENU_MARKER_RIGHT = "<"
MENU_MARKER_GAP = 6  # between the markers of the selected item and its label
MENU_SECTION_GAP = 10  # between the heading, the dividers and the entries
MENU_DIVIDER_COLOR = (184, 111, 80)
MENU_DIVIDER_THICKNESS = 1  # art pixels
MENU_DIVIDER_PADDING = 16  # how far each divider extends past the widest entry
MENU_DIVIDER_ICON_GAP = 4  # empty space on each side of the divider icon
GAME_TITLE_FONT_SIZE = 3 * UI_FONT_SIZE
SCREEN_TITLE_FONT_SIZE = 2 * UI_FONT_SIZE

# End screens
END_SCREEN_TITLE_FONT_SIZE = 3 * UI_FONT_SIZE
END_SCREEN_OVERLAY_ALPHA = 200  # 0 shows the level untouched, 255 hides it
END_SCREEN_INPUT_DELAY = 0.4  # seconds keys are ignored after the screen opens
END_SCREEN_MAIN_MENU_LABEL = "Main Menu"
GAME_OVER_TITLE = "Game Over"
GAME_OVER_TITLE_COLOR = HUD_HEALTH_COLOR
GAME_OVER_RETRY_LABEL = "Retry"
WIN_TITLE = "You Win"
WIN_TITLE_COLOR = (62, 137, 72)
WIN_NEXT_LABEL = "Next Level"
END_SCREEN_RESULT_LABEL = "Player {number} - {result}"  # one line per player in multiplayer
END_SCREEN_RESULTS = {PLAYER_FINISHED: "Won", PLAYER_DEAD: "Died", PLAYER_GONE: "Left"}
END_SCREEN_RESULT_GAP = 4  # between the result lines
GUEST_WAITING_LABEL = "Waiting for host"  # in place of the entries only the host can choose
SPECTATE_LABEL = "Spectating Player {number}"
SPECTATE_BOTTOM = 8  # from the bottom of the screen
NOTICE_MARGIN = 8  # from the bottom left corner
GUEST_LEFT_LABEL = "Player {number} left"
GUEST_LEFT_NOTICE_TIME = 4.0  # seconds
HOST_LOST_LABEL = "Lost connection to host"
HOST_LOST_COLOR = HUD_HEALTH_COLOR

# Weapon picker
PICKER_SLOT_SIZE = 18
PICKER_SLOT_GAP = 2
PICKER_MARGIN = 4  # from the bottom right corner
PICKER_TEXT_GAP = 3  # between the key hint and the slots
PICKER_SLOT_COLOR = (24, 20, 37)
PICKER_BORDER_COLOR = (117, 106, 85)
PICKER_BORDER = 1
PICKER_UNAVAILABLE_ALPHA = 150  # the background shows through the slots that cannot be picked
PICKER_UNAVAILABLE_MARK = "?"
PICKER_HINT_COLOR = (170, 156, 126)

# Settings screen
SETTINGS_TITLE = "Settings"
SETTINGS_MUSIC_LABEL = "Music: {percent}%"
SETTINGS_SOUND_LABEL = "Sound effects: {percent}%"
SETTINGS_KEY_LABEL = "{action}: {key}"
SETTINGS_WAITING_KEY = "press a key"
SETTINGS_BACK_LABEL = "Back"
SETTINGS_KEY_TAKEN = "{key} is already in use"
SETTINGS_NOT_A_KEY = "Only keyboard keys"
SETTINGS_MESSAGE_BOTTOM = 22

# Multiplayer menu
MENU_MESSAGE_COLOR = HUD_HEALTH_COLOR
MENU_MESSAGE_BOTTOM = 62  # from the bottom of the screen, under the entries

# Room screen
ROOM_MARGIN = 8  # from the top and side edges
ROOM_CODE_FONT_SIZE = 2 * UI_FONT_SIZE
ROOM_CODE_TOP = 26  # below the back entry
ROOM_CARD_SIZE = (192, 88)
ROOM_CARD_GAP = 16
ROOM_CARD_TOP = 60
ROOM_CARD_COLOR = (*PICKER_SLOT_COLOR, 215)
ROOM_CARD_BORDER_COLOR = PICKER_BORDER_COLOR
ROOM_CARD_LOCAL_COLOR = (99, 199, 77)  # frame of the player at this screen
ROOM_CARD_BORDER = 2
ROOM_CARD_TITLE_TOP = 10  # rows inside a card, from its top
ROOM_CARD_WEAPON_TOP = 32  # the waiting text of an empty slot
ROOM_CARD_ICON_TOP = 36
ROOM_CARD_ICON_SCALE = 2  # whole numbers keep the pixel art sharp
ROOM_LEVEL_TOP = 182
ROOM_START_TOP = 206
ROOM_BACK_LABEL = "Back"
ROOM_START_LABEL = "Start"
ROOM_LEVEL_LABEL = "Level: {name}"
ROOM_PLAYER_LABEL = "Player {number}"
ROOM_WAITING_TEXT = "Waiting for player..."
ROOM_UNKNOWN_NAME = PICKER_UNAVAILABLE_MARK  # weapon or level this version does not have

# Join screen
JOIN_TITLE = "Join room"
JOIN_HINT = "Type the room code"
JOIN_TITLE_TOP = 56
JOIN_HINT_TOP = 96
JOIN_FIELD_TOP = 116
JOIN_ERROR_TOP = 160
JOIN_WAITING_TEXT = "Waiting..."
TEXT_INPUT_FONT_SIZE = 2 * UI_FONT_SIZE
TEXT_INPUT_PADDING = 8
TEXT_INPUT_COLOR = ROOM_CARD_COLOR
TEXT_INPUT_BORDER_COLOR = PICKER_BORDER_COLOR
TEXT_INPUT_BORDER = 1
TEXT_INPUT_CURSOR = "_"
TEXT_INPUT_BLINK_TIME = 0.5  # seconds the cursor stays on, then off

# Multiplayer messages
ROOM_HOSTING_ERROR = "Can't host on port {port}"
ROOM_HOST_ADDRESS_ERROR = "Invalid {variable}"
ROOM_INVALID_CODE = "Invalid room code"
ROOM_UNREACHABLE = "Can't reach the host"
ROOM_FULL = "Room is full"
ROOM_HOST_LEFT = "The host left the room"
ROOM_CONNECTION_LOST = "Connection lost"


@dataclass(frozen=True)
class ControlEntry:
    action: str  # key of KEY_BINDINGS
    label: str
    extra_actions: tuple[str, ...] = ()  # other keys of KEY_BINDINGS that do the same


MENU_CONTROLS = [
    ControlEntry("move_left", "Move Left"),
    ControlEntry("move_right", "Move Right"),
    ControlEntry("jump", "Jump"),
    ControlEntry("shoot", "Shoot"),
    ControlEntry("melee_attack", "Melee"),
    ControlEntry("toggle_debug", "Debug View"),
    ControlEntry("pause", "Pause", extra_actions=("menu_back",)),
]
