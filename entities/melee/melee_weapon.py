from entities.melee.melee_stats import MeleeStats
from system.patterns.spatial_grid import SpatialGrid
from system.physics.geometry import Rect


class MeleeWeapon:
    """One melee attack with a cooldown, the timing is driven by AttackState"""

    def __init__(self, stats: MeleeStats, targets: SpatialGrid):
        self.stats = stats
        self.targets = targets
        self.cooldown_timer = 0.0
        self.facing = 1
        self.already_hit: set = set()

    @property
    def damage(self) -> float:
        return self.stats.damage

    @property
    def direction(self) -> int:
        return self.facing

    def update(self, dt) -> None:
        self.cooldown_timer = max(0.0, self.cooldown_timer - dt)

    def can_attack(self) -> bool:
        return self.cooldown_timer <= 0

    def start(self, owner) -> None:
        """Begin a new swing: lock the facing and forget previous hits"""
        self.cooldown_timer = self.stats.cooldown
        self.facing = owner.facing
        self.already_hit.clear()
        owner.play_sound(self.stats.sound)

    def is_active(self, elapsed) -> bool:
        """True while the hitbox can hit, elapsed is the time since the attack started"""
        return self.stats.startup <= elapsed < self.stats.startup + self.stats.active

    def hitbox(self, owner) -> Rect:
        """World rect of the attack in front of the owner"""
        offset_x, offset_y = self.stats.offset
        rect = Rect(0, 0, round(self.stats.range), round(self.stats.size))
        rect.set_center(owner.rect.centerx, owner.rect.centery + offset_y)
        if self.facing > 0:
            rect.set_left(owner.rect.right + offset_x)
        else:
            rect.set_right(owner.rect.left - offset_x)
        return rect

    def swing(self, owner) -> int:
        """Called every step while the attack is in its active phase, each target is hit once per swing.
        Returns how many hits landed this step"""
        rect = self.hitbox(owner)
        landed = 0
        for target in self.targets.query(rect):
            if target is owner or target in self.already_hit:
                continue
            if rect.colliderect(target.rect):
                self.already_hit.add(target)
                if target.on_hit(self):
                    landed += 1
        return landed
