from entities.projectile.flyweight import ProjectileFlyweight
from system.physics.geometry import Rect, Vector2


class Projectile:

    def __init__(self):
        self.flyweight: ProjectileFlyweight | None = None
        self.owner = None
        self.position = Vector2()
        self.velocity = Vector2()
        self.rect = Rect(0, 0, 0, 0)
        self.age = 0.0
        self.active = False

    @property
    def damage(self) -> float:
        return self.flyweight.damage

    @property
    def direction(self) -> int:
        return 1 if self.velocity.x > 0 else -1

    def activate(self, flyweight, owner, center, direction):
        self.flyweight = flyweight
        self.owner = owner
        x, y = center
        self.position.update(x, y)
        self.velocity.update(direction * flyweight.speed, 0)
        self.rect.width = self.rect.height = flyweight.radius * 2
        self.rect.set_center(round(self.position.x), round(self.position.y))
        self.age = 0.0
        self.active = True

    def update(self, dt, bounds):
        self.position.x += self.velocity.x * dt
        self.position.y += self.velocity.y * dt
        self.rect.set_center(round(self.position.x), round(self.position.y))
        self.age += dt
        if self.age >= self.flyweight.lifetime or not bounds.colliderect(self.rect):
            self.active = False
