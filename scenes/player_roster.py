from constants import PLAYER_ACTIVE, PLAYER_DEAD, PLAYER_FINISHED, PLAYER_GONE
from entities.player.hazel import Hazel
from scenes.level_view import PlayerStatus, status_of


def followed_index(states: list[str], local_index: int) -> int:
    """The local player, or the other one while the local one is out of play"""
    order = [local_index, *(index for index in range(len(states)) if index != local_index)]
    return next((index for index in order if states[index] == PLAYER_ACTIVE), local_index)


class PlayerRoster:
    """The players of a level and which of them are still in play"""

    def __init__(self, players: list[Hazel]):
        self.players = players
        self.finished: set[int] = set()  # reached the ending
        self.gone: set[int] = set()  # left the game

    def state_of(self, index: int) -> str:
        if index in self.gone:
            return PLAYER_GONE
        if index in self.finished:
            return PLAYER_FINISHED
        return PLAYER_ACTIVE if self.players[index].is_alive else PLAYER_DEAD

    def states(self) -> list[str]:
        return [self.state_of(index) for index in range(len(self.players))]

    def active(self) -> list[Hazel]:
        return [player for player, state in zip(self.players, self.states()) if state == PLAYER_ACTIVE]

    def present(self) -> list[tuple[int, Hazel]]:
        """Every player still in the game, dead or not"""
        return [(index, player) for index, player in enumerate(self.players) if index not in self.gone]

    def finish(self, index: int) -> None:
        self.finished.add(index)
        self.players[index].win()

    def leave(self, index: int) -> None:
        self.gone.add(index)

    def followed(self, local_index: int) -> Hazel:
        return self.players[followed_index(self.states(), local_index)]

    def statuses(self) -> list[PlayerStatus]:
        return [status_of(player, state) for player, state in zip(self.players, self.states())]
