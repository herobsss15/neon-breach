import pygame as pg
from pygame import Vector2 as V

from entities.enemies.base import Enemy
from game.settings import (
    AMBER, ENEMY_RADIUS, HUNTER_DASH_SPEED, MELEE_STOP_DISTANCE,
    RONIN_REACH, RONIN_RECOVERY, RONIN_SPEED, RONIN_WINDUP, WHITE,
)
from systems.collision import clear_path, move, player_hitbox, pursuit_direction, trace, unit


class Ronin(Enemy):
    color = AMBER
    strike_range = RONIN_REACH
    windup_time = RONIN_WINDUP
    attack_time = 0

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.speed = RONIN_SPEED * difficulty.enemy_speed
        self.shot_interval = RONIN_RECOVERY / difficulty.fire_rate
        self.aim = V(-1, 0)
        self.windup = 0.0
        self.rush = 0.0

    def update(self, dt, player_pos, walls, _bullets):
        target = player_hitbox(player_pos)
        if self.rush > 0:
            old = self.pos
            travel = self.aim*HUNTER_DASH_SPEED*min(dt, self.rush)
            destination = move(old, travel, ENEMY_RADIUS, walls)
            if destination.distance_squared_to(old + travel) > .001:
                self.rush = 0
                return False
            self.pos = destination
            self.rush = max(0, self.rush-dt)
            return bool(target.inflate(14, 14).clipline(old, self.pos)
                        and clear_path(self.pos, player_pos, walls))
        if self.windup > 0:
            self.windup = max(0, self.windup-dt)
            if self.windup == 0:
                self.timer = self.shot_interval
                self.rush = self.attack_time
                if not self.rush:
                    tip = self.pos + self.aim*self.strike_range
                    return bool(target.clipline(self.pos, tip) and clear_path(self.pos, player_pos, walls))
            return False

        delta = player_pos-self.pos
        self.aim = unit(delta) or self.aim
        self.timer -= dt
        if self.timer <= 0 and delta.length() <= self.strike_range and clear_path(self.pos, player_pos, walls):
            self.windup = self.windup_time
        elif delta.length() > MELEE_STOP_DISTANCE:
            direction = pursuit_direction(self.pos, player_pos, walls)
            self.pos = move(self.pos, direction*self.speed*dt, ENEMY_RADIUS, walls)
        return False

    def draw(self, surface, player_pos, walls):
        side = self.aim.rotate(90)
        points = (self.pos+self.aim*17, self.pos-self.aim*10+side*12, self.pos-self.aim*10-side*12)
        pg.draw.polygon(surface, (30,28,39), points)
        pg.draw.polygon(surface,self.color,points,2)
        visor = self.pos+self.aim*5
        pg.draw.line(surface, WHITE, visor-side*4, visor+side*4, 2)
        blade = self.pos-side*13
        pg.draw.line(surface, self.color, blade-self.aim*8, blade+self.aim*13, 2)
        if self.windup or self.rush:
            end = trace(self.pos, self.aim, self.strike_range, walls)
            pg.draw.line(surface,AMBER if self.windup else WHITE,self.pos,end,2)
