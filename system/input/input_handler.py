from dataclasses import dataclass

from entities.player.commands import AttackCommand, Command, JumpCommand, LeftCommand, RightCommand, ShootCommand, StopCommand
from settings import FOCUS_LOST, KEY_BINDINGS, KEY_DOWN, KEY_UP, MAX_QUEUED_PRESSES
from system.patterns.event_queue import Event

_JUMP = JumpCommand()
_SHOOT = ShootCommand()
_ATTACK = AttackCommand()
_MOVEMENT = {-1: LeftCommand(), 0: StopCommand(), 1: RightCommand()}


@dataclass(frozen=True)
class InputState:
    """What one player asks for in one step, small enough to send over the network"""
    move: int = 0  # -1 left, 0 stop, 1 right
    shoot: bool = False  # held
    jumps: int = 0  # presses since the last step
    attacks: int = 0

    def to_message(self) -> dict:
        """Convert to a dict that can be sent over the network"""
        return {"type": "input", "move": self.move, "shoot": self.shoot, "jumps": self.jumps, "attacks": self.attacks}

    @classmethod
    def from_message(cls, message: dict) -> "InputState | None":
        """Convert from a dict received over the network, or None if invalid"""
        move, shoot = message.get("move"), message.get("shoot")
        jumps, attacks = message.get("jumps"), message.get("attacks")
        if move not in (-1, 0, 1) or type(shoot) is not bool:
            return None
        if any(type(count) is not int or not 0 <= count <= MAX_QUEUED_PRESSES for count in (jumps, attacks)):
            return None
        return cls(move, shoot, jumps, attacks)

    def merged(self, newer: "InputState") -> "InputState":
        """The newer held keys, with the presses of both"""
        jumps = min(self.jumps + newer.jumps, MAX_QUEUED_PRESSES)
        attacks = min(self.attacks + newer.attacks, MAX_QUEUED_PRESSES)
        return InputState(newer.move, newer.shoot, jumps, attacks)

    def held_only(self) -> "InputState":
        """Forget the presses, keep the held keys"""
        return InputState(self.move, self.shoot)


def commands_for(state: InputState) -> list[Command]:
    """Convert an InputState to a list of Commands to execute"""
    commands = [_MOVEMENT[state.move], *[_JUMP] * state.jumps, *[_ATTACK] * state.attacks] # movement, how many jumps and attacks
    # Holding the button keeps the command (with the cooldown)
    if state.shoot:
        commands.append(_SHOOT)
    return commands


class InputHandler:
    """Turn key events into the input of one player without knowing the player"""

    def __init__(self):
        self._held: set[str] = set()
        self._jumps = 0
        self._attacks = 0

    def handle_event(self, event: Event):
        if event.type == KEY_DOWN:
            self._held.add(event.key)
            if event.is_press("jump"):
                self._jumps = min(self._jumps + 1, MAX_QUEUED_PRESSES)
            elif event.is_press("melee_attack"):
                self._attacks = min(self._attacks + 1, MAX_QUEUED_PRESSES)
        elif event.type == KEY_UP:
            self._held.discard(event.key)
        elif event.type == FOCUS_LOST:
            self.release()

    def _holding(self, action: str) -> bool:
        return any(key in self._held for key in KEY_BINDINGS[action])

    def sample(self) -> InputState:
        """Movement and shooting as held now, presses consumed exactly once"""
        move = int(self._holding("move_right")) - int(self._holding("move_left"))
        state = InputState(move, self._holding("shoot"), self._jumps, self._attacks)
        self.clear()
        return state

    def clear(self):
        """Forget the presses, keys still held keep counting"""
        self._jumps = 0
        self._attacks = 0

    def release(self):
        """Forget everything, for when key releases can be missed"""
        self._held.clear()
        self.clear()
