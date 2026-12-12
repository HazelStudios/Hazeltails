from pathlib import Path

import pygame

from system.animation import frame_count
from system.palette import tint_grays


class SpriteSet:
    """Frames of every animation of one entity type"""

    def __init__(
        self,
        directory: Path,
        config: dict[str, dict],
        frame_size: tuple[int, int],
        anchor: tuple[int, int],
        scale: int,
        flash_color: tuple[int, int, int],
        color: tuple[int, int, int],
    ):
        self.frames: dict[tuple[str, int, bool], list[pygame.Surface]] = {}
        self.anchors: dict[tuple[str, int], tuple[int, int]] = {}
        for name, spec in config.items():
            size = spec.get("frame_size", frame_size)
            anchor_x, anchor_y = spec.get("anchor", anchor)
            right = self._load_strip(directory / f"{name}.png", frame_count(spec), size, scale, color)
            left = [pygame.transform.flip(frame, True, False) for frame in right]
            for facing, frames in ((1, right), (-1, left)):
                self.frames[name, facing, False] = frames
                self.frames[name, facing, True] = [self._flashed(frame, flash_color) for frame in frames]
            # Art faces right, the anchor of the mirrored frames is mirrored too
            self.anchors[name, 1] = (anchor_x * scale, anchor_y * scale)
            self.anchors[name, -1] = ((size[0] - anchor_x) * scale, anchor_y * scale)

    def frame(self, name, index, facing, flash: bool = False):
        return self.frames[name, facing, flash][index]

    def anchor(self, name, facing):
        """Point of the frame that sits on the entity's feet"""
        return self.anchors[name, facing]

    def _load_strip(self, path, count: int, size, scale, color) -> list[pygame.Surface]:
        """Horizontal strip with the frames side by side, tinted, then scaled without smoothing"""
        strip = pygame.image.load(path).convert_alpha()
        width, height = size
        if strip.get_size() != (width * count, height):
            raise ValueError(
                f"{path.name} is {strip.get_width()}x{strip.get_height()}, "
                f"expected {count} frames of {width}x{height} ({width * count}x{height})"
            )
        strip = tint_grays(strip, color)
        return [
            pygame.transform.scale_by(strip.subsurface((index * width, 0, width, height)), scale)
            for index in range(count)
        ]

    def _flashed(self, frame, color):
        flashed = frame.copy()
        flashed.fill(color, special_flags=pygame.BLEND_RGB_ADD)
        return flashed
