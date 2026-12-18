from pathlib import Path

import pygame

from system.graphics.animation import AnimationClip, PhasedClip
from system.graphics.palette import tint_grays


class SpriteSet:
    """Frames of every animation of one entity type, the art faces right"""

    def __init__(
        self,
        directory: Path,
        clips: dict[str, AnimationClip | PhasedClip],
        anchor: tuple[int, int] | None,
        color: tuple[int, int, int],
    ):
        self.anchor = anchor  # point of the frame that sits on the position it is drawn at
        self.frames = {
            name: self._load_strip(directory / f"{name}.png", clip.frames, color)
            for name, clip in clips.items()
        }

    def _load_strip(self, path, count, color) -> list[pygame.Surface]:
        """Cut a horizontal strip with the frames side by side"""
        strip = tint_grays(pygame.image.load(path).convert_alpha(), color)
        width, height = strip.get_width() // count, strip.get_height()
        if width * count != strip.get_width():
            raise ValueError(f"{path.name} is {strip.get_width()} pixels wide, it does not fit {count} equal frames")
        return [strip.subsurface((index * width, 0, width, height)) for index in range(count)]

    def draw(self, surface, name, index, position, facing, flash_color=None) -> None:
        frame = self.frames[name][index]
        anchor_x, anchor_y = self.anchor or frame.get_rect().center
        if facing < 0:
            frame = pygame.transform.flip(frame, True, False)
            anchor_x = frame.get_width() - anchor_x
        if flash_color is not None:
            frame = frame.copy()
            frame.fill(flash_color, special_flags=pygame.BLEND_RGB_ADD)
        surface.blit(frame, (position[0] - anchor_x, position[1] - anchor_y))
