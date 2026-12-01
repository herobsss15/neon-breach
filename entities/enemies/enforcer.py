import pygame as pg

from entities.bullet import Bullet
from entities.enemies.base import Enemy
from game.settings import (
    AMBER, ENEMY_MUZZLE_OFFSET, ENEMY_RADIUS, ENFORCER_BULLET_SPEED,
    ENFORCER_INTERVAL, ENFORCER_SPEED, ENFORCER_STOP_DISTANCE, PINK,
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
        aim = unit(player_pos-self.pos)
        pg.draw.circle(surface,(70,22,42),self.pos,18)
        pg.draw.circle(surface,self.color,self.pos,14,2)
        pg.draw.line(surface,self.color,self.pos,self.pos+aim*23,5)
        if self.timer < .25:
            pg.draw.circle(surface,AMBER,self.pos,20,1)
