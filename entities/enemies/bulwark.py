import math

import pygame as pg
from pygame import Vector2 as V

from entities.enemies.enforcer import Enforcer
from game.settings import BULWARK_GUARD_ANGLE, BULWARK_TURN_SPEED, CYAN
from systems.collision import unit


class Bulwark(Enforcer):
    color = CYAN
    guard_angle = BULWARK_GUARD_ANGLE

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.facing = V(-1, 0)
        self.turn_speed = BULWARK_TURN_SPEED * difficulty.enemy_speed

    def update(self, dt, player_pos, walls, bullets):
        delta = player_pos-self.pos
        if delta.length_squared():
            angle = (self.facing.angle_to(delta) + 180) % 360 - 180
            limit = self.turn_speed*dt
            self.facing.rotate_ip(max(-limit, min(limit, angle)))
        super().update(dt, player_pos, walls, bullets)

    def blocks(self, attacker_pos):
        approach = unit(attacker_pos-self.pos)
        return approach.dot(self.facing) >= math.cos(math.radians(self.guard_angle))

    def draw(self, surface, player_pos, walls):
        super().draw(surface, player_pos, walls)
        inner = [self.pos+self.facing.rotate(angle)*16 for angle in range(-self.guard_angle,self.guard_angle+1,10)]
        arc = [self.pos+self.facing.rotate(angle)*20 for angle in range(-self.guard_angle,self.guard_angle+1,10)]
        pg.draw.lines(surface, (44,108,126), False, inner, 2)
        pg.draw.lines(surface,self.color,False,arc,4)
