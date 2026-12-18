from settings import KEY_BINDINGS, LEVEL_ACTIONS
from system.settings import MUSIC_VOLUME, SOUND_VOLUME, VOLUME_STEPS


class Preferences:
    """Volumes and keys chosen by the player, back to the defaults when the game closes"""

    def __init__(self):
        self.music_volume = MUSIC_VOLUME
        self.sound_volume = SOUND_VOLUME

    def change_music_volume(self, step: int) -> None:
        self.music_volume = min(max(self.music_volume + step, 0), VOLUME_STEPS)

    def change_sound_volume(self, step: int) -> None:
        self.sound_volume = min(max(self.sound_volume + step, 0), VOLUME_STEPS)

    def rebind(self, action: str, key: str) -> bool:
        """False when another action of the level already uses the key"""
        if any(key in KEY_BINDINGS[other] for other in LEVEL_ACTIONS if other != action):
            return False
        KEY_BINDINGS[action][0] = key
        return True
