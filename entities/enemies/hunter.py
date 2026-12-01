import pygame as pg

from entities.enemies.ronin import Ronin
from game.settings import HUNTER_DASH_DURATION, HUNTER_REACH, HUNTER_RECOVERY, HUNTER_SPEED, HUNTER_WINDUP, MINT


class Hunter(Ronin):
    color = MINT
    strike_range = HUNTER_REACH
    windup_time = HUNTER_WINDUP
    attack_time = HUNTER_DASH_DURATION

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.speed = HUNTER_SPEED * difficulty.enemy_speed
        self.shot_interval = HUNTER_RECOVERY / difficulty.fire_rate

    def draw(self, surface, player_pos, walls):
        super().draw(surface, player_pos, walls)
        pg.draw.circle(surface,self.color,self.pos,20,1)
        for direction in (-1, 1):
            thruster = self.pos+self.aim.rotate(90)*direction*10
            pg.draw.line(surface, self.color, thruster-self.aim*16, thruster-self.aim*8, 3)
