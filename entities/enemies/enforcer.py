import pygame as pg
from pygame import Vector2 as V

from entities.bullet import Bullet
from entities.enemies.base import Enemy
from game.settings import (
    AMBER, ENEMY_MUZZLE_OFFSET, ENEMY_RADIUS, ENFORCER_BULLET_SPEED,
    ENFORCER_INTERVAL, ENFORCER_SPEED, ENFORCER_STOP_DISTANCE, PINK, WHITE,
)
from systems.collision import clear_path, move, unit


class Enforcer(Enemy):
    color = PINK

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.shot_interval = ENFORCER_INTERVAL / difficulty.fire_rate
        self.speed = ENFORCER_SPEED * difficulty.enemy_speed
        self.bullet_speed = ENFORCER_BULLET_SPEED * difficulty.bullet_speed

    def update(self, dt, player_pos, walls, bullets):
        delta = player_pos-self.pos
        if delta.length() > ENFORCER_STOP_DISTANCE:
            self.pos = move(self.pos, unit(delta)*self.speed*dt, ENEMY_RADIUS, walls)
        self.timer -= dt
        if self.timer <= 0 and clear_path(self.pos, player_pos, walls):
            self.fire(unit(delta), walls, bullets)
            self.timer = self.shot_interval

    def fire(self, aim, walls, bullets):
        # Spawn on the guard's side of cover, even when the muzzle overlaps it.
        muzzle = self.pos + aim*ENEMY_MUZZLE_OFFSET
        origin = muzzle if clear_path(self.pos, muzzle, walls) else self.pos
        bullets.append(Bullet(origin, aim*self.bullet_speed))

    def draw(self, surface, player_pos, walls):
        pos = self.pos
        aim = unit(player_pos-pos) or V(-1, 0)
        side = aim.rotate(90)
        shoulders = (
            pos+aim*11+side*11, pos-aim*8+side*15, pos-aim*14+side*9,
            pos-aim*14-side*9, pos-aim*8-side*15, pos+aim*11-side*11,
        )
        pg.draw.polygon(surface, (47,22,42), shoulders)
        pg.draw.polygon(surface, self.color, shoulders, 2)
        pg.draw.line(surface, (71,47,69), pos-aim*6-side*10, pos-aim*6+side*10, 3)
        barrel = pos+aim*23
        pg.draw.line(surface, self.color, pos+aim*6, barrel, 5)
        pg.draw.line(surface, WHITE, barrel-aim*4, barrel, 2)
        if self.timer < .25:
            pg.draw.circle(surface, AMBER, pos, 20, 1)
