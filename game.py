"""Game Loop pattern: the game advances in fixed time steps, however long each frame takes to draw"""
import pygame

from scenes.base import Scene
from scenes.menus.navigation import main_menu
from settings import FIXED_DT, MAX_FRAME_TIME, TARGET_FPS, WINDOW_CLOSED
from system.audio import AudioPlayer
from system.graphics.renderer import Renderer
from system.input.input_device import pump
from system.patterns.event_queue import EventQueue
from system.preferences import Preferences


class Game:
    def __init__(self):
        self.renderer = Renderer()
        self.audio = AudioPlayer()
        self.preferences = Preferences()
        self.clock = pygame.time.Clock()
        self.events = EventQueue()
        self.scene = main_menu(self.change_scene, self.quit, self.preferences)
        self.running = False

    def change_scene(self, scene: Scene) -> None:
        self.play_sounds()  # the last ones of the scene that closes
        self.scene = scene

    def quit(self) -> None:
        self.running = False
        self.scene.close()

    def run(self):
        self.running = True
        budget = 0.0
        try:
            while self.running:
                # Bound catch-up work after a stall or window drag.
                frame_time = min(self.clock.tick(TARGET_FPS) / 1000.0, MAX_FRAME_TIME)
                self.handle_events()
                if not self.running:
                    break

                budget += frame_time
                while budget >= FIXED_DT:
                    self.update(FIXED_DT)
                    budget -= FIXED_DT
                self.update_audio()
                self.render()
        finally:
            self.scene.close()

    def handle_events(self):
        pump(self.events)
        self.scene.poll(self.events)
        # A scene changed by an event gets the events that follow it
        while (event := self.events.poll()) is not None:
            if event.type == WINDOW_CLOSED:
                self.quit()
                return
            self.scene.handle_event(event)
            if not self.running:
                return

    def update(self, dt):
        self.scene.update(dt)

    def update_audio(self):
        self.audio.set_volumes(self.preferences.music_volume, self.preferences.sound_volume)
        self.play_sounds()
        self.audio.play_music(self.scene.music)
        self.audio.set_paused(self.scene.paused)

    def play_sounds(self):
        """Each sound plays once, even if several entities made it on the same frame"""
        for sound in set(self.scene.sounds):
            self.audio.play(sound)
        self.scene.sounds.clear()

    def render(self):
        self.renderer.render(self.scene)
