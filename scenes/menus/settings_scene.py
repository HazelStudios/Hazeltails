from collections.abc import Callable
from functools import partial

from constants import SOUND_MENU_MOVE, SOUND_MENU_SELECT
from entities.player.loadout import Loadout
from scenes.menus.menu_scene import MenuScene
from settings import FOCUS_LOST, KEY_BINDINGS, KEY_DOWN, REBINDABLE_ACTIONS
from system.input.input_device import is_keyboard_key
from system.patterns.event_queue import Event
from system.preferences import Preferences
from system.settings import VOLUME_STEPS
from ui.settings import (
    MENU_CONTROLS,
    SETTINGS_BACK_LABEL,
    SETTINGS_KEY_LABEL,
    SETTINGS_KEY_TAKEN,
    SETTINGS_MESSAGE_BOTTOM,
    SETTINGS_MUSIC_LABEL,
    SETTINGS_NOT_A_KEY,
    SETTINGS_SOUND_LABEL,
    SETTINGS_TITLE,
    SETTINGS_WAITING_KEY,
)
from ui.widgets.menu import Menu, MenuItem


class SettingsScene(MenuScene):
    """Volumes, changed with left and right, and the keys of some actions"""
    message_bottom = SETTINGS_MESSAGE_BOTTOM

    def __init__(self, preferences: Preferences, on_back: Callable[[], None], loadout: Loadout):
        self.preferences = preferences
        self.waiting: str | None = None  # action that gets the next key
        self.music_item = MenuItem("")
        self.sound_item = MenuItem("")
        self.controls = [entry for entry in MENU_CONTROLS if entry.action in REBINDABLE_ACTIONS]
        self.key_items = [MenuItem("", partial(self.wait_for_key, entry.action)) for entry in self.controls]
        self.update_labels()
        back = MenuItem(SETTINGS_BACK_LABEL, on_back)
        menu = Menu(SETTINGS_TITLE, [self.music_item, self.sound_item, *self.key_items, back])
        super().__init__(menu, on_back, loadout)

    def update_labels(self) -> None:
        self.music_item.label = SETTINGS_MUSIC_LABEL.format(percent=self.preferences.music_volume * 100 // VOLUME_STEPS)
        self.sound_item.label = SETTINGS_SOUND_LABEL.format(percent=self.preferences.sound_volume * 100 // VOLUME_STEPS)
        for entry, item in zip(self.controls, self.key_items):
            key = SETTINGS_WAITING_KEY if entry.action == self.waiting else KEY_BINDINGS[entry.action][0].upper()
            item.label = SETTINGS_KEY_LABEL.format(action=entry.label, key=key)

    def handle_event(self, event: Event):
        if self.waiting is not None:
            if event.type in (KEY_DOWN, FOCUS_LOST):  # not the release of the key that opened the wait
                self.choose_key(event)
        elif event.is_press("menu_left"):
            self.change_volume(-1)
        elif event.is_press("menu_right"):
            self.change_volume(1)
        else:
            super().handle_event(event)

    def change_volume(self, step: int) -> None:
        item = self.menu.items[self.menu.index]
        if item is self.music_item:
            self.preferences.change_music_volume(step)
        elif item is self.sound_item:
            self.preferences.change_sound_volume(step)
        else:
            return
        self.sounds.append(SOUND_MENU_MOVE)
        self.update_labels()

    def wait_for_key(self, action: str) -> None:
        self.waiting = action
        self.update_labels()

    def choose_key(self, event: Event) -> None:
        action = self.waiting
        self.waiting = None
        self.sounds.append(SOUND_MENU_SELECT)
        cancelled = event.type == FOCUS_LOST or event.is_press("menu_back")
        if not cancelled and not is_keyboard_key(event.key):
            self.message = SETTINGS_NOT_A_KEY
        elif not cancelled and not self.preferences.rebind(action, event.key):
            self.message = SETTINGS_KEY_TAKEN.format(key=event.key.upper())
        self.update_labels()
