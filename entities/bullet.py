from pygame import Vector2 as V

from game.settings import ARENA
from systems.collision import clear_path


class Bullet:
    def __init__(self, pos, vel):
        self.pos, self.vel = V(pos), V(vel)

    def update(self, dt, walls):
        old = V(self.pos)
        self.pos += self.vel*dt
        return ARENA.collidepoint(self.pos) and clear_path(old, self.pos, walls)
