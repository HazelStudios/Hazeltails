from dataclasses import dataclass


@dataclass(frozen=True)
class AnimationClip:
    """Timing of one animation, shared by every entity that plays it"""
    durations: tuple[float, ...]
    loop: bool = True

    @property
    def length(self):
        return sum(self.durations)


def frame_count(spec: dict):
    """Frames of an animation in a config entry, given directly or split by phase"""
    if "phase_frames" in spec:
        return sum(spec["phase_frames"])
    return spec["frames"]


def phase_durations(phases: tuple[float, ...], phase_frames: tuple[int, ...]) -> tuple[float, ...]:
    """Split each phase evenly by its frames, so the animation follows the phase timings"""
    return tuple(phase / frames for phase, frames in zip(phases, phase_frames) for _ in range(frames))


def build_clips(config: dict[str, dict], phases: tuple[float, ...] = ()) -> dict[str, AnimationClip]:
    """Clips from an animation config, entries with phase_frames are split over the given phases"""
    clips = {}
    for name, spec in config.items():
        if "phase_frames" in spec:
            durations = phase_durations(phases, spec["phase_frames"])
        else:
            durations = (spec["frame_time"],) * spec["frames"]
        clips[name] = AnimationClip(durations, spec.get("loop", True))
    return clips


class Animator:
    """Which animation an entity is playing and for how long, without any image"""

    def __init__(self, clips: dict[str, AnimationClip], initial: str):
        self.clips = clips
        self.name = initial
        self.elapsed = 0.0

    def play(self, *names: str, restart: bool = False) -> None:
        """Play the first of the names that has a clip, the time only resets when the animation changes"""
        for name in names:
            if name in self.clips:
                if restart or name != self.name:
                    self.name = name
                    self.elapsed = 0.0
                return
        raise KeyError(f"No animation among {names}, expected one of {sorted(self.clips)}")

    def update(self, dt: float) -> None:
        self.elapsed += dt

    @property
    def frame_index(self):
        clip = self.clips[self.name]
        time = self.elapsed % clip.length if clip.loop else self.elapsed
        for index, duration in enumerate(clip.durations):
            if time < duration:
                return index
            time -= duration
        return len(clip.durations) - 1  # non looping clips hold the last frame
