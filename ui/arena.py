"""Cached floor art and lighting for the corporation's four sectors."""
from dataclasses import dataclass
from functools import lru_cache
from math import sin

import pygame as pg

from game.settings import ARENA, H, W


@dataclass(frozen=True)
class Sector:
    floor: tuple[int, int, int]
    accent: tuple[int, int, int]
    pattern: str


DEFAULT_SECTOR = Sector((12, 22, 34), (46, 202, 223), 'concourse')
SECTORS = {
    'Corporate Breach': DEFAULT_SECTOR,
    'Security Lockdown': Sector((27, 21, 22), (245, 156, 60), 'checkpoint'),
    'Containment Grid': Sector((11, 28, 29), (87, 224, 151), 'laboratory'),
    'Executive Override': Sector((25, 17, 38), (197, 113, 241), 'executive'),
}


def tint(color, strength):
    return tuple(round(channel * strength) for channel in color)


@lru_cache(maxsize=24)
def glow(radius, color):
    light = pg.Surface((radius*2, radius*2))
    for r in range(radius, 0, -2):
        strength = .29 * (1-r/(radius+1))**2
        pg.draw.circle(light, tint(color, strength), (radius, radius), r)
    return light


def cast_light(surface, position, radius, color):
    light = glow(radius, color)
    surface.blit(light, light.get_rect(center=position), special_flags=pg.BLEND_RGB_ADD)


def draw_floor(surface, sector):
    accent = sector.accent
    seam = tint(accent, .24)
    inset = ARENA.inflate(-52, -54)
    pg.draw.rect(surface, tint(accent, .11), inset, 1)
    if sector.pattern == 'checkpoint':
        for y in range(132, 570, 78):
            for x in range(58, W-55, 100):
                points = [(x, y), (x+47, y-22), (x+54, y-22), (x+7, y)]
                pg.draw.polygon(surface, tint(accent, .16), points)
        for y in (119, 531):
            pg.draw.line(surface, seam, (55, y), (W-55, y), 2)
    elif sector.pattern == 'laboratory':
        for y in range(130, 560, 64):
            for x in range(70, W-67, 92):
                cell = pg.Rect(x, y, 70, 42)
                pg.draw.rect(surface, tint(accent, .18), cell, 1, border_radius=7)
                pg.draw.circle(surface, seam, (x+8, y+8), 2)
                pg.draw.line(surface, seam, (x+16, y+8), (x+35, y+8), 1)
    elif sector.pattern == 'executive':
        center = ARENA.center
        for step in range(65, 450, 85):
            diamond = [(center[0]-step, center[1]), (center[0], center[1]-step*.54),
                       (center[0]+step, center[1]), (center[0], center[1]+step*.54)]
            pg.draw.polygon(surface, seam, diamond, 1)
        for y in (118, 544):
            pg.draw.line(surface, tint(accent, .28), (69, y), (W-69, y), 1)
    else:
        for x in range(56, W-45, 56):
            pg.draw.line(surface, tint(accent, .12), (x, 111), (x, H-48))
        for y in range(125, 555, 73):
            pg.draw.line(surface, tint(accent, .12), (47, y), (W-47, y))
        for y in (142, 147, 513, 518):
            pg.draw.line(surface, seam, (64, y), (W-64, y))


def draw_wall(surface, wall, sector):
    accent = sector.accent
    pg.draw.rect(surface, (5, 9, 16), wall.move(5, 7), border_radius=4)
    pg.draw.rect(surface, (17, 23, 37), wall, border_radius=4)
    pg.draw.rect(surface, tint(accent, .42), wall, 2, border_radius=4)
    inset = wall.inflate(-12, -12)
    pg.draw.rect(surface, (28, 37, 51), inset, border_radius=3)
    pg.draw.line(surface, tint(accent, .74), inset.topleft, (inset.right-1, inset.top), 2)
    panel = inset.inflate(-8, -12)
    if sector.pattern == 'laboratory':
        pg.draw.rect(surface, (11, 42, 45), panel, border_radius=6)
        for y in range(panel.top+5, panel.bottom-3, 14):
            pg.draw.line(surface, tint(accent, .40), (panel.left+4, y), (panel.right-5, y), 2)
            pg.draw.circle(surface, tint(accent, .80), (panel.centerx, y), 2)
    elif sector.pattern == 'executive':
        pg.draw.rect(surface, (32, 24, 47), panel, border_radius=3)
        box = panel.inflate(-6, -4)
        crest = (box.midtop, box.midright, box.midbottom, box.midleft)
        pg.draw.polygon(surface, (133, 101, 65), crest, 1)
        pg.draw.circle(surface, tint(accent, .66), box.center, 3)
    elif sector.pattern == 'checkpoint':
        for y in range(panel.top, panel.bottom, 8):
            pg.draw.line(surface, (49, 51, 60), (panel.left, y), (panel.right-1, y), 2)
        for x in range(panel.left+2, panel.right-3, 7):
            pg.draw.line(surface, tint(accent, .72), (x, panel.bottom), (x+3, panel.bottom-5), 2)
    else:
        pg.draw.rect(surface, (18, 42, 57), panel, border_radius=3)
        for y in range(panel.top+5, panel.bottom-2, 13):
            pg.draw.line(surface, tint(accent, .38), (panel.left+3, y), (panel.right-4, y))
    for x in (wall.left+5, wall.right-6):
        pg.draw.circle(surface, tint(accent, .75), (x, wall.bottom-5), 2)


class ArenaArt:
    def __init__(self):
        self.backgrounds = {}

    def sector(self, level):
        return SECTORS.get(level.name, DEFAULT_SECTOR)

    def background(self, level):
        if level.name not in self.backgrounds:
            sector = self.sector(level)
            surface = pg.Surface((W, H))
            surface.fill((6, 10, 19))
            pg.draw.rect(surface, sector.floor, ARENA)
            surface.set_clip(ARENA)
            draw_floor(surface, sector)
            for x in (96, W//2, W-96):
                for y in (ARENA.top+12, ARENA.bottom-10):
                    cast_light(surface, (x, y), 82, sector.accent)
                    pg.draw.line(surface, tint(sector.accent, .60), (x-16, y), (x+16, y), 2)
            for wall in level.walls:
                cast_light(surface, (wall.centerx, wall.top), 70, sector.accent)
            for wall in level.walls:
                draw_wall(surface, wall, sector)
            surface.set_clip(None)
            pg.draw.rect(surface, tint(sector.accent, .47), ARENA, 2)
            self.backgrounds[level.name] = surface
        return self.backgrounds[level.name]

    def draw_gate(self, surface, gate, color, now):
        pulse = (1 + sin(now*3.2))*.5
        cast_light(surface, gate.center, 52, color)
        pg.draw.rect(surface, tint(color, .09+.07*pulse), gate, border_radius=4)
        pg.draw.rect(surface, color, gate, 2, border_radius=4)
        for x in (gate.left+5, gate.right-6):
            pg.draw.line(surface, tint(color, .63), (x, gate.top+10), (x, gate.bottom-11), 2)
