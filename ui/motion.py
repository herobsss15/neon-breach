"""Screen chrome animated independently of gameplay."""
from math import sin

import pygame as pg

from game.settings import CYAN, H, W
from game.states import State
from ui.arena import tint


class MenuMotion:
    ENTER_TIME = .28

    def __init__(self):
        self.state = None
        self.time = 0.0
        self.age = 0.0

    def update(self, state, dt):
        self.time += dt
        if state != self.state:
            self.state = state
            self.age = 0.0
        self.age = min(self.ENTER_TIME, self.age+dt)

    def draw(self, surface, state):
        opacity = .48 + .22*sin(self.time*2.6)
        color = tint(CYAN, opacity)
        if state == State.MENU:
            center = pg.Vector2(W//2, 282)
            for radius in (150, 172, 198):
                pg.draw.circle(surface, tint(CYAN, .10), center, radius, 1)
            sweep = pg.Vector2(198, 0).rotate(self.time*30)
            pg.draw.circle(surface, color, center+sweep, 3)

        rails = pg.Rect(43, 102, W-86, H-145)
        expansion = min(1, self.age/self.ENTER_TIME)
        length = 14 + round(35*(1-(1-expansion)**3))
        for x, dx in ((rails.left, 1), (rails.right, -1)):
            for y, dy in ((rails.top, 1), (rails.bottom, -1)):
                pg.draw.lines(surface, color, False,
                              [(x+dx*length, y), (x, y), (x, y+dy*length)], 2)
        # Keep the scan in the margins so labels remain readable throughout.
        y = rails.top + int((self.time*75) % rails.height)
        for x in (rails.left, rails.right):
            pg.draw.line(surface, color, (x, y), (x, y+8), 2)
