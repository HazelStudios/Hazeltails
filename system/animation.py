from dataclasses import dataclass


@dataclass(frozen=True)
class AnimationClip:
    """Timing of one animation, shared by every entity that plays it"""
    frames: int
    frame_time: float  # seconds each frame stays on screen
    loop: bool = True

    def frame_at(self, elapsed: float) -> int:
        index = int(elapsed / self.frame_time)
        if self.loop:
            return index % self.frames
        return min(index, self.frames - 1)  # hold the last frame


@dataclass(frozen=True)
class PhasedClip:
    """Animation played once, where each phase has its own number of frames and duration"""
    phases: tuple[tuple[int, float], ...]  # (frames, seconds)

    @property
    def frames(self) -> int:
        return sum(frames for frames, _ in self.phases)

    def frame_at(self, elapsed: float) -> int:
        first_frame = 0
        for frames, seconds in self.phases:
            if elapsed < seconds:
                return first_frame + int(elapsed / seconds * frames)
            elapsed -= seconds
            first_frame += frames
        return self.frames - 1  # hold the last frame


class Animator:
    """Which animation an entity is playing and for how long, without any image"""

    def __init__(self, clips: dict[str, AnimationClip | PhasedClip], initial: str):
        self.clips = clips
        self.name = initial
        self.elapsed = 0.0

    def play(self, name: str) -> None:
        """The time only resets when the animation changes"""
        if name != self.name:
            self.name = name
            self.elapsed = 0.0

    def update(self, dt: float) -> None:
        self.elapsed += dt

    @property
    def frame_index(self) -> int:
        return self.clips[self.name].frame_at(self.elapsed)
