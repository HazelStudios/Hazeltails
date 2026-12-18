"""Command pattern: each action is an object, the input creates it and Hazel receives it"""
from abc import ABC, abstractmethod
from dataclasses import dataclass

from entities.player.hazel import Hazel


class Command(ABC):
    @abstractmethod
    def execute(self, player: Hazel):
        pass


class MovementCommand(Command):
    direction: int

    def execute(self, player: Hazel) -> None:
        if player.knockback_timer <= 0:
            player.move(self.direction)


@dataclass(frozen=True)
class LeftCommand(MovementCommand):
    direction = -1


@dataclass(frozen=True)
class RightCommand(MovementCommand):
    direction = 1


class StopCommand(MovementCommand):
    direction = 0


class AttackCommand(Command):
    def execute(self, player: Hazel) -> None:
        player.melee_attack()

class ShootCommand(Command):
    def execute(self, player: Hazel) -> None:
        player.shoot()


class JumpCommand(Command):
    def execute(self, player: Hazel) -> None:
        player.jump()
