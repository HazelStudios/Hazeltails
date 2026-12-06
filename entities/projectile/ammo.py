class Ammo:
    """Limited shots for a weapon"""

    def __init__(self, capacity):
        self.capacity = capacity
        self.current = capacity

    def consume(self):
        if self.current <= 0:
            return False
        self.current -= 1
        return True

    def refill(self, amount):
        self.current = min(self.capacity, self.current + amount)
