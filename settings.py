from pathlib import Path
import pygame
from entities.player.constants import ACTION_JUMP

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

KEY_BINDINGS = {
    "move_left": [pygame.K_a, pygame.K_LEFT],
    "move_right": [pygame.K_d, pygame.K_RIGHT],
    ACTION_JUMP: [pygame.K_SPACE],
    "toggle_vision": [pygame.K_m],
    "shoot": [pygame.K_k],
    "melee_attack": [pygame.K_l],
    "pause": [pygame.K_p],
    "restart": [pygame.K_r],
    "menu_up": [pygame.K_w, pygame.K_UP],
    "menu_down": [pygame.K_s, pygame.K_DOWN],
    "menu_left": [pygame.K_a, pygame.K_LEFT],
    "menu_right": [pygame.K_d, pygame.K_RIGHT],
    "menu_select": [pygame.K_RETURN, pygame.K_SPACE],
    "menu_back": [pygame.K_ESCAPE],
    "text_submit": [pygame.K_RETURN, pygame.K_KP_ENTER],
    "text_erase": [pygame.K_BACKSPACE],
    "change_weapon": [pygame.K_z],
    "exit_to_menu": [pygame.K_RETURN],  # inside a level, only while the controls panel is open
}
