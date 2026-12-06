from dataclasses import dataclass
import pygame

@dataclass(frozen=True)
class NPCSpawn:
    kind: str
    position: tuple[int, int]
    facing: int = 1

    def __post_init__(self):
        if self.facing not in (1, -1):
            raise ValueError(f"NPC spawn facing must be 1 or -1, got {self.facing}")

class Level:
    """Temporary level geometry"""

    def __init__(self):
        self.bounds = pygame.Rect(0, 0, 2200, 720)
        self.spawn = (80, 400)
        self.npc_spawns = [
            NPCSpawn("stalker", (1100, 452)),
            NPCSpawn("shooter", (1950, 252), -1),
        ]
        self.platforms = [
            pygame.Rect(0, 500, 800, 220),
            pygame.Rect(940, 500, 1260, 220),
            pygame.Rect(280, 400, 160, 24),
            pygame.Rect(540, 310, 160, 24),
            pygame.Rect(1040, 390, 180, 24),
            pygame.Rect(1260, 300, 180, 24),
            pygame.Rect(1490, 390, 280, 24),
            pygame.Rect(1850, 300, 180, 24),
            pygame.Rect(1010, 390, 30, 120),  # wall on the floor, inside the NPC's wander area
            pygame.Rect(-32, 0, 32, 720),
            pygame.Rect(2200, 0, 32, 720),
        ]

    def get_platforms(self):
        return self.platforms
