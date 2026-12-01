import math
import random

import pygame as pg
from pygame import Vector2 as V

from game.settings import AFTERIMAGE_TIME, CYAN, H, SHAKE_TIME, SLASH_DURATION, SPARK_TIME, W, WHITE


class Effects:
    def __init__(self, aim):
        self.particles = []
        self.afterimages = []
        self.slash_aim = V(aim)
        self.hitstop = 0.0
        self.shake = 0.0
        self.shake_strength = 0

    def impact(self, strength):
        self.shake = SHAKE_TIME
        self.shake_strength = strength

    def burst(self,pos,color):
        for _ in range(14):
            velocity = V(1, 0).rotate(random.uniform(0, 360)) * random.uniform(80, 240)
            self.particles.append((V(pos), velocity, SPARK_TIME, color))

    def update(self, dt):
        self.shake = max(0, self.shake - dt)
        self.particles = [(pos + vel*dt, vel, life-dt, color)
                          for pos, vel, life, color in self.particles if life > dt]
        self.afterimages = [(pos, aim, life-dt)
                            for pos, aim, life in self.afterimages if life > dt]


    def simulation_time(self, dt):
        frozen = min(self.hitstop, dt)
        self.hitstop -= frozen
        return dt - frozen

    def record_dash(self, previous_pos, player):
        if player.pos == previous_pos:
            return
        if not self.afterimages or previous_pos.distance_squared_to(self.afterimages[-1][0]) >= 64:
            self.afterimages.append((previous_pos, V(player.aim), AFTERIMAGE_TIME))

    def draw_player_trails(self, s, p, reach):
        if self.afterimages or p.slash > 0:
            effects = pg.Surface((W,H),pg.SRCALPHA)
            for pos, aim, life in self.afterimages:
                alpha = int(125 * life / AFTERIMAGE_TIME)
                pg.draw.circle(effects,(*CYAN,alpha),pos,12,2)
                pg.draw.line(effects,(*CYAN,alpha),pos+aim*9,pos+aim*29,3)
            if p.slash > 0:
                fade = p.slash / SLASH_DURATION
                radius = reach
                tip_angle = 75 - 110 * fade
                angles = [tip_angle - step*5 for step in range(9)]
                trail = [p.pos + self.slash_aim.rotate(angle)*radius for angle in angles]
                pg.draw.lines(effects,(*CYAN,int(95*fade)),False,trail,10)
                pg.draw.lines(effects,(*CYAN,int(220*fade)),False,trail,4)
                pg.draw.lines(effects,(*WHITE,int(255*fade)),False,trail[:3],2)
            s.blit(effects,(0,0))


    def draw_impacts(self, s, shake_enabled):
        for pos, vel, life, color in self.particles:
            fade = life / SPARK_TIME
            spark = tuple(int(component * fade) for component in color)
            pg.draw.line(s,spark,pos,pos-vel*.04*fade,2)
        if self.shake > 0 and shake_enabled:
            strength = self.shake_strength * self.shake / SHAKE_TIME
            age = SHAKE_TIME - self.shake
            offset = (round(math.cos(age*130)*strength), round(math.sin(age*170)*strength))
            scene = s.copy()
            s.fill((9,13,24))
            s.blit(scene,offset)
