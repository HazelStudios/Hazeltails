class Health:
    def __init__(self, maximum: float):
        self.maximum = maximum
        self.current = maximum

    @property
    def alive(self) -> bool:
        return self.current > 0

    @property
    def ratio(self) -> float:
        return self.current / self.maximum

    def damage(self, amount: float) -> bool:
        if not self.alive:
            return False
        self.current = max(0.0, self.current - amount)
        return not self.alive

    def reset(self) -> None:
        self.current = self.maximum
