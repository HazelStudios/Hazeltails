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

# State of each player in a level, also sent from the host to the guest.
PLAYER_ACTIVE: Final = "active"
PLAYER_DEAD: Final = "dead"
PLAYER_FINISHED: Final = "finished"  # reached the ending
PLAYER_GONE: Final = "gone"  # left the game
PLAYER_STATES: Final = (PLAYER_ACTIVE, PLAYER_DEAD, PLAYER_FINISHED, PLAYER_GONE)

# How a level ended.
END_WIN: Final = "win"
END_GAME_OVER: Final = "game_over"
