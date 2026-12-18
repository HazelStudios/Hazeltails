from constants import ANIMATION_HURT, ANIMATION_IDLE
from system.graphics.animation import Animator


class Animated:
    """Entities with an animation for each state, and a short pose when they are hurt"""
    animator: Animator
    base_animation = ANIMATION_IDLE  # the one of the current state
    hurt_timer = 0.0

    def set_animation(self, anim_name: str) -> None:
        """Called by a state when it is entered."""
        self.base_animation = anim_name
        self.animator.play(anim_name)

    def current_pose(self) -> str:
        """Animation to show right now, entities override it to play others over the state's"""
        return self.base_animation

    def update_animation(self, dt) -> None:
        """Attacks and deaths are never interrupted by another pose"""
        self.hurt_timer = max(0.0, self.hurt_timer - dt)
        if self.is_alive and self.fsm.current is not self.attack_state:
            self.animator.play(ANIMATION_HURT if self.hurt_timer > 0 else self.current_pose())
        self.animator.update(dt)
