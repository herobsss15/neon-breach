import pygame as pg
from pygame import Vector2 as V

from entities.enemies.enforcer import Enforcer
from game.settings import ARENA, SENTINEL_BULLET_SPEED, SENTINEL_INTERVAL, SENTINEL_WINDUP, VIOLET, WHITE
from systems.collision import clear_path, trace, unit


class Sentinel(Enforcer):
    color = VIOLET
    windup_time = SENTINEL_WINDUP

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.bullet_speed = SENTINEL_BULLET_SPEED * difficulty.bullet_speed
        self.shot_interval = SENTINEL_INTERVAL / difficulty.fire_rate
        self.aim = V(-1, 0)
        self.windup = 0.0

    def update(self, dt, player_pos, walls, bullets):
        if self.windup > 0:
            self.windup = max(0, self.windup-dt)
            if self.windup == 0:
                self.fire(self.aim, walls, bullets)
                self.timer = self.shot_interval
            return
        delta = player_pos-self.pos
        self.aim = unit(delta) or self.aim
        self.timer -= dt
        if self.timer <= 0 and clear_path(self.pos, player_pos, walls):
            self.windup = self.windup_time

    def draw(self, surface, player_pos, walls):
        if self.windup:
            edge = ARENA.clipline(self.pos, self.pos + self.aim*1200)[-1]
            target = trace(self.pos, self.aim, V(edge).distance_to(self.pos), walls)
            pg.draw.line(surface,self.color,self.pos,target,1)
        side = self.aim.rotate(90)
        points = (self.pos+self.aim*18, self.pos+side*12, self.pos-self.aim*18, self.pos-side*12)
        pg.draw.polygon(surface, (37,24,55), points)
        pg.draw.polygon(surface,self.color,points,2)
        scope = self.pos+self.aim*6
        pg.draw.circle(surface, self.color, scope, 4, 1)
        pg.draw.circle(surface, WHITE, scope, 2)
        for direction in (-1, 1):
            rail = self.pos+side*direction*7
            pg.draw.line(surface, self.color, rail-self.aim*6, rail+self.aim*4, 1)
