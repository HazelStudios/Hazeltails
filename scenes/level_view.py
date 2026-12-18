from dataclasses import dataclass
from constants import END_GAME_OVER, END_WIN, PLAYER_ACTIVE, PLAYER_STATES
from net.settings import SNAPSHOT_TIME_DECIMALS


def player_sprite(index: int) -> str:
    return f"player{index}"


@dataclass(frozen=True)
class ActorView:
    """What the renderer needs to draw a player or an NPC, the host sends it to the guest"""
    sprite: str  # player_sprite(index) or the NPC kind
    feet: tuple[int, int]
    animation: str
    frame: int
    facing: int
    flash: bool

    def encode(self) -> list:
        return [self.sprite, *self.feet, self.animation, self.frame, self.facing, self.flash]

    @classmethod
    def decode(cls, data) -> "ActorView":
        sprite, x, y, animation, frame, facing, flash = data
        return cls(str(sprite), (int(x), int(y)), str(animation), int(frame), 1 if facing > 0 else -1, bool(flash))


def view_of(entity, sprite: str) -> ActorView:
    # The swing keeps the side it started on, even if the entity turns during it
    swinging = entity.melee is not None and entity.fsm.current is entity.attack_state
    facing = entity.melee.facing if swinging else entity.facing
    x, y = entity.rect.midbottom
    return ActorView(sprite, (int(x), int(y)), entity.animator.name, entity.animator.frame_index, facing,
                     entity.flash_visible)


@dataclass(frozen=True)
class ProjectileView:
    kind: int  # index in projectile_flyweights()
    center: tuple[int, int]
    age: float
    direction: int

    def encode(self) -> list:
        return [self.kind, *self.center, round(self.age, SNAPSHOT_TIME_DECIMALS), self.direction]

    @classmethod
    def decode(cls, data) -> "ProjectileView":
        kind, x, y, age, direction = data
        return cls(int(kind), (int(x), int(y)), float(age), 1 if direction > 0 else -1)


@dataclass(frozen=True)
class PlayerStatus:
    """The resource meters of one player"""
    health: float
    max_health: float
    ammo: int | None
    ammo_capacity: int | None
    state: str = PLAYER_ACTIVE

    def encode(self) -> list:
        return [self.health, self.max_health, self.ammo, self.ammo_capacity, self.state]

    @classmethod
    def decode(cls, data) -> "PlayerStatus":
        health, max_health, ammo, capacity, state = data
        if state not in PLAYER_STATES or (ammo is None) != (capacity is None):
            raise ValueError("bad player status")
        ammo, capacity = (None, None) if ammo is None else (int(ammo), int(capacity))
        return cls(float(health), float(max_health), ammo, capacity, state)


def status_of(player, state: str) -> PlayerStatus:
    ammo = player.weapon.ammo
    if ammo is None:
        return PlayerStatus(player.health.current, player.health.maximum, None, None, state)
    return PlayerStatus(player.health.current, player.health.maximum, ammo.current, ammo.capacity, state)


@dataclass(frozen=True)
class Snapshot:
    """Everything the guest draws, as the host last simulated it"""
    npcs: list[ActorView]
    projectiles: list[ProjectileView]
    statuses: list[PlayerStatus]
    players: list[ActorView | None]  # None when not drawn
    barriers_closed: bool
    end: str | None = None
    sounds: list[str] = ()  # played on the host since the last snapshot

    def to_message(self) -> dict:
        return {
            "type": "snapshot",
            "npcs": [view.encode() for view in self.npcs],
            "projectiles": [view.encode() for view in self.projectiles],
            "players": [[status.encode(), None if view is None else view.encode()]
                        for status, view in zip(self.statuses, self.players)],
            "barriers": self.barriers_closed,
            "end": self.end,
            "sounds": list(self.sounds),
        }

    @classmethod
    def from_message(cls, message: dict) -> "Snapshot | None":
        """None when the message is malformed"""
        try:
            npcs = [ActorView.decode(data) for data in message["npcs"]]
            projectiles = [ProjectileView.decode(data) for data in message["projectiles"]]
            statuses = [PlayerStatus.decode(status) for status, _ in message["players"]]
            players = [None if view is None else ActorView.decode(view) for _, view in message["players"]]
            end = message["end"]
            if end not in (None, END_WIN, END_GAME_OVER):
                return None
            sounds = message["sounds"]
            if not all(isinstance(sound, str) for sound in sounds):
                return None
            return cls(npcs, projectiles, statuses, players, bool(message["barriers"]), end, sounds)
        except (KeyError, TypeError, ValueError, OverflowError):
            return None
