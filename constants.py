from typing import Final

# Actions shared by Hazel's and the NPCs' state machines.
ACTION_DIE: Final = "die"
ACTION_ATTACK: Final = "attack"

# Teams, projectiles do not hit their own team.
TEAM_PLAYER: Final = "player"
TEAM_ENEMY: Final = "enemy"
TEAM_NEUTRAL: Final = "neutral"

# Animations shared by Hazel and the NPCs, also the names of their sprite files.
ANIMATION_IDLE: Final = "idle"
ANIMATION_WALK: Final = "walk"
ANIMATION_DEAD: Final = "die"
ANIMATION_ATTACK: Final = "attack"
ANIMATION_JUMP: Final = "jump"
ANIMATION_FALL: Final = "fall"
ANIMATION_HURT: Final = "hurt"
