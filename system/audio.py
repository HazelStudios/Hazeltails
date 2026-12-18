from pathlib import Path

import pygame

from system.settings import MUSIC_PLAYED_ONCE, MUSIC_VOLUME, SOUND_VOLUME, SOUNDS_DIR


class AudioPlayer:
    """Plays the sounds and the music of the scenes, silent on a computer without a sound device"""

    def __init__(self):
        self.enabled = pygame.mixer.get_init() is not None
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.track: Path | None = None
        self.paused = False
        if not self.enabled:
            return
        for path in SOUNDS_DIR.glob("*.wav"):
            self.sounds[path.stem] = pygame.mixer.Sound(path)
            self.sounds[path.stem].set_volume(SOUND_VOLUME)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)

    def play(self, name):
        if self.enabled and name in self.sounds:  # the host may send a sound this copy lacks
            self.sounds[name].play()

    def play_music(self, track: Path | None):
        """The music only restarts when the track changes"""
        if not self.enabled or track == self.track: # If its the same track, do nothing
            return
        self.track = track
        self.paused = False
        if track is None:
            pygame.mixer.music.stop()
            return
        pygame.mixer.music.load(track)
        # Loop music unless it is a one-time track like the game over or win music
        pygame.mixer.music.play(0 if track in MUSIC_PLAYED_ONCE else -1)

    def set_paused(self, paused: bool):
        if not self.enabled or paused == self.paused:
            return
        self.paused = paused
        if paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()
