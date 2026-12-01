from abc import ABC, abstractmethod

from pygame import Vector2 as V


class Enemy(ABC):
    def __init__(self, x, y, delay, difficulty):
        self.pos = V(x, y)
        self.timer = delay / difficulty.fire_rate

    def blocks(self, _attacker_pos):
        return False

    @abstractmethod
    def update(self, dt, player_pos, walls, bullets):
        """Advance the enemy and report whether it landed a melee attack."""

    @abstractmethod
    def draw(self, surface, player_pos, walls):
        """Draw the enemy and its attack cues."""
