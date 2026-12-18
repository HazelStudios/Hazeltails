from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

TITLE = "Hazeltails"
WINDOW_SIZE = (960, 540)
TARGET_FPS = 60
FIXED_DT = 1.0 / 120.0
MAX_FRAME_TIME = 0.1

# Health bar settings
HEALTH_BAR_COLOR = (88, 204, 110)
HEALTH_BAR_BACKGROUND_COLOR = (110, 35, 40)
HEALTH_BAR_BORDER_COLOR = (235, 235, 235)

# Event types of the game's event queue
KEY_DOWN = "key down"
KEY_UP = "key up"
WINDOW_CLOSED = "window closed"
FOCUS_LOST = "focus lost"
NET_MESSAGE = "net message"
NET_LOST = "net lost"
EVENT_QUEUE_SIZE = 256

# Key events carry the name of the key, the mouse buttons have these
MOUSE_LEFT = "mouse1"
MOUSE_RIGHT = "mouse2"
MOUSE_BUTTONS = {1: MOUSE_LEFT, 3: MOUSE_RIGHT}  # pygame button number: its name
MAX_QUEUED_PRESSES = 4  # jumps or attacks remembered between two steps

# Keys and mouse buttons of each action
KEY_BINDINGS = {
    "move_left": ["a", "left"],
    "move_right": ["d", "right"],
    "jump": ["space"],
    "toggle_debug": ["m"],
    "shoot": ["k", MOUSE_LEFT],
    "melee_attack": ["l", MOUSE_RIGHT],
    "pause": ["p"],
    "menu_up": ["w", "up"],
    "menu_down": ["s", "down"],
    "menu_left": ["a", "left"],
    "menu_right": ["d", "right"],
    "menu_select": ["return", "space"],
    "menu_back": ["escape"],
    "text_submit": ["return", "enter"],
    "text_erase": ["backspace"],
    "change_weapon": ["z"],
    "exit_to_menu": ["return"],  # inside a level, only while the controls panel is open
}
REBINDABLE_ACTIONS = ("jump", "shoot", "melee_attack")
# Actions used inside a level can't bind to the same key
LEVEL_ACTIONS = (*REBINDABLE_ACTIONS, "move_left", "move_right", "toggle_debug", "pause", "menu_back", "exit_to_menu")
