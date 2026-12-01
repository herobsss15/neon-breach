from dataclasses import dataclass

from pygame import Rect

from entities.enemies.base import Enemy


@dataclass(frozen=True)
class Level:
    name: str
    spawn: tuple[int, int]
    walls: tuple[Rect, ...]
    exit: Rect
    enemies: tuple[tuple[type[Enemy], int, int, float], ...]
    hint: str
    shutdown_terminal: tuple[int, int] | None = None
