from abc import ABC, abstractmethod
from pathlib import Path

import pygame

from system.settings import MENU_MUSIC


class Scene(ABC):
    """Small contract shared by gameplay, future menus and other screens"""
    music: Path | None = MENU_MUSIC  # what should be playing now, None for silence
    paused = False  # also pauses the music

    def __init__(self):
        self.sounds: list[str] = []  # sounds waiting to be played

    @abstractmethod
    def handle_event(self, event: str) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def render(self, surface: pygame.Surface) -> None:
        pass

    def close(self) -> None:
        """Release what the screen holds, called when the game quits"""
