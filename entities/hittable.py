from constants import TEAM_NEUTRAL
from entities.health import Health
from entities.settings import HIT_BLINK_INTERVAL, HIT_FLASH_DURATION


class Hittable:
    """Entities that projectiles and melee attacks can hit"""
    health: Health
    team = TEAM_NEUTRAL
    hit_flash_timer = 0.0
    invulnerable_timer = 0.0
    invulnerability_time = 0.0

    @property
    def is_alive(self) -> bool:
        return self.health.alive

    @property
    def flash_visible(self) -> bool:
        if self.is_alive and self.invulnerable_timer > 0:
            elapsed = self.invulnerability_time - self.invulnerable_timer
            return int(elapsed / HIT_BLINK_INTERVAL) % 2 == 0
        return self.hit_flash_timer > 0

    def on_hit(self, source):
        if not self.is_alive or self.invulnerable_timer > 0:
            return False
        self.take_damage(source.damage, source)
        return True

    def take_damage(self, amount, source=None):
        self.hit_flash_timer = HIT_FLASH_DURATION
        self.invulnerable_timer = self.invulnerability_time
        if self.health.damage(amount):
            self.on_death()
        else:
            self.on_hurt(source)

    def on_death(self):
        """Called once, by the hit that took the last hit point"""

    def on_hurt(self, source):
        """Called by every hit that did not kill"""

    def update_hit_timers(self, dt):
        self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)
