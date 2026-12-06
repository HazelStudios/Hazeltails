from typing import Final

# Actions shared by Hazel's and the NPCs' state machines.
ACTION_DIE: Final = "die"
ACTION_ATTACK: Final = "attack"

# Teams, projectiles do not hit their own team.
TEAM_PLAYER: Final = "player"
TEAM_ENEMY: Final = "enemy"
TEAM_NEUTRAL: Final = "neutral"

# Animation identifiers used until the animation system is implemented.
ANIMATION_IDLE: Final = "idle"
ANIMATION_WALK: Final = "walk"
ANIMATION_DEAD: Final = "die"
ANIMATION_ATTACK: Final = "attack"
