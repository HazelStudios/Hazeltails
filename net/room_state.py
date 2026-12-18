from dataclasses import dataclass
from net.settings import HOST_SLOT, MAX_PLAYERS


@dataclass(frozen=True)
class RoomState:
    """Snapshot of the room as the server last sent it"""
    you: int  # 1 is the host
    level: int
    players: tuple[int | None, int | None]  # weapon index of each slot, None when empty

    @property
    def is_host(self) -> bool:
        return self.you == HOST_SLOT + 1

    @property
    def my_weapon(self) -> int:
        return self.players[self.you - 1]

    @classmethod
    def from_message(cls, message: dict) -> "RoomState | None":
        """None when the snapshot is malformed"""
        try:
            players = tuple(None if player is None else int(player["weapon"]) for player in message["players"])
            state = cls(int(message["you"]), int(message["level"]), players)
        except (KeyError, TypeError, ValueError, OverflowError):
            return None
        if len(players) != MAX_PLAYERS or not 1 <= state.you <= MAX_PLAYERS or state.my_weapon is None:
            return None
        return state
