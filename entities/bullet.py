from pygame import Vector2 as V


class Bullet:
    def __init__(self, pos, vel):
        self.pos, self.vel = V(pos), V(vel)

    def update(self, dt):
        self.pos += self.vel*dt
