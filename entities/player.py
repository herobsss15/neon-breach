import pygame as pg
from pygame import Vector2 as V

from game.settings import DASH_COOLDOWN, DASH_DURATION, DASH_SPEED, PLAYER_RADIUS, PLAYER_SPEED
from systems.collision import move, unit


class Player:
    def __init__(self, difficulty, spawn):
        self.pos = V(spawn)
        self.aim = V(1, 0)
        self.dash_dir = V(1, 0)
        self.dash = self.cooldown = self.slash = self.attack_cd = 0.0
        self.focus = 1.0
        self.dash_cooldown = DASH_COOLDOWN * difficulty.dash_cooldown

    def update(self, dt, keys, mouse, walls):
        aim = unit(V(mouse)-self.pos)
        if aim.length_squared():
            self.aim = aim
        direction = unit(V(keys[pg.K_d]-keys[pg.K_a], keys[pg.K_s]-keys[pg.K_w]))
        self.cooldown = max(0, self.cooldown-dt)
        self.attack_cd = max(0, self.attack_cd-dt)
        self.slash = max(0, self.slash-dt)
        if self.dash > 0:
            self.pos = move(self.pos, self.dash_dir*DASH_SPEED*dt, PLAYER_RADIUS, walls)
            self.dash = max(0, self.dash-dt)
        else:
            self.pos = move(self.pos, direction*PLAYER_SPEED*dt, PLAYER_RADIUS, walls)

    def start_dash(self, keys):
        if self.cooldown <= 0:
            direction = unit(V(keys[pg.K_d]-keys[pg.K_a], keys[pg.K_s]-keys[pg.K_w]))
            self.dash_dir = direction if direction.length_squared() else self.aim
            self.dash, self.cooldown = DASH_DURATION, self.dash_cooldown
            return True
        return False
