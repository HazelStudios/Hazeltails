"""Flyweight pattern: the data that every projectile of a kind shares, with the factory that creates it once"""
class ProjectileFlyweight:

    def __init__(self, shared_state: dict):
        self._shared_state = shared_state
        self.radius: int = shared_state["radius"]
        self.speed: float = shared_state["speed"]
        self.lifetime: float = shared_state["lifetime"]
        self.cooldown: float = shared_state["cooldown"]
        self.color: tuple[int, int, int] = shared_state["color"]
        self.damage: float = shared_state["damage"]
        self.ammo_replenish: int = shared_state.get("ammo_replenish", 0)
        self.sprite: str | None = shared_state.get("sprite")


class ProjectileFlyweightFactory:

    _flyweights: dict[str, ProjectileFlyweight] = {}

    def get_key(self, state: dict):
        return "_".join(f"{k}:{state[k]}" for k in sorted(state.keys()))

    def get_flyweight(self, shared_state: dict):
        key = self.get_key(shared_state)

        if not self._flyweights.get(key):
            self._flyweights[key] = ProjectileFlyweight(shared_state)

        return self._flyweights[key]
