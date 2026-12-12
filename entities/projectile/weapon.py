from entities.projectile.ammo import Ammo
from entities.projectile.flyweight import ProjectileFlyweight
from entities.projectile.manager import ProjectileManager


class Weapon:
    """Fires one kind of projectile with a cooldown and ammo limit, if applicable"""

    def __init__(self, flyweight: ProjectileFlyweight, manager: ProjectileManager, ammo: Ammo | None = None):
        self.flyweight = flyweight
        self.manager = manager
        self.ammo = ammo
        self.cooldown_timer = 0.0

    def update(self, dt):
        self.cooldown_timer = max(0.0, self.cooldown_timer - dt)

    def can_fire(self) -> bool:
        return self.cooldown_timer <= 0

    def fire_forward(self, owner) -> bool:
        x = owner.rect.right if owner.facing > 0 else owner.rect.left
        return self.fire(owner, (x, owner.rect.centery), owner.facing)

    def fire(self, owner, origin, direction) -> bool:
        if self.cooldown_timer > 0:
            return False
        if self.ammo is not None and not self.ammo.consume():
            return False
        self.cooldown_timer = self.flyweight.cooldown
        self.manager.spawn(self.flyweight, owner, origin, direction)
        return True

    def replenish(self, hits):
        """Refill ammo for the melee hits the owner just landed"""
        if self.ammo is not None:
            self.ammo.refill(hits * self.flyweight.ammo_replenish)
