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

# Sound effects, also the names of their files.
SOUND_HAZEL_JUMP: Final = "hazel_jump"
SOUND_HAZEL_SHOOT: Final = "hazel_shoot"
SOUND_HAZEL_ATTACK: Final = "hazel_attack"
SOUND_HAZEL_HURT: Final = "hazel_hurt"
SOUND_STALKER_ATTACK: Final = "stalker_attack"
SOUND_STALKER_HURT: Final = "stalker_hurt"
SOUND_STALKER_DEATH: Final = "stalker_death"
SOUND_SHOOTER_ATTACK: Final = "shooter_attack"
SOUND_SHOOTER_HURT: Final = "shooter_hurt"
SOUND_SHOOTER_DEATH: Final = "shooter_death"
SOUND_MENU_MOVE: Final = "menu_move"
SOUND_MENU_SELECT: Final = "menu_select"
