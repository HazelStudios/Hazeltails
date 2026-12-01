from entities.health import Health
from settings import HIT_FLASH_DURATION


class Hittable:
    """Entities that projectiles and melee attacks can hit"""
    health: Health
    hit_flash_timer = 0.0
    invulnerable_timer = 0.0
    invulnerability_time = 0.0

    @property
    def is_alive(self) -> bool:
        return self.health.alive

    def on_hit(self, source) -> bool:
        if not self.is_alive or self.invulnerable_timer > 0:
            return False
        self.hit_flash_timer = HIT_FLASH_DURATION
        self.invulnerable_timer = self.invulnerability_time
        if self.health.damage(source.damage):
            self.on_death()
        else:
            self.on_hurt(source)
        return True

    def on_death(self):
        """Called once, by the hit that took the last hit point"""

    def on_hurt(self, source):
        """Called by every hit that did not kill"""

    def knock_back(self, direction: int, speed: float, duration: float):
        """Entities that can be pushed override this"""

    def update_hit_timers(self, dt):
        self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)
