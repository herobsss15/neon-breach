from enum import Enum, auto

from pygame import Vector2 as V

from game.settings import (
    ARENA, ATTACK_COOLDOWN, CYAN, HITSTOP, KATANA_FORWARD_DOT,
    KATANA_POINT_BLANK, PARRY_POINT_BLANK, PINK, SLASH_DURATION, WHITE,
)
from systems.collision import clear_path, first_wall_impact, player_hitbox, unit


class HitSource(Enum):
    PROJECTILE = auto()
    MELEE = auto()


def within_swing(delta, aim, reach, point_blank):
    return delta.length() < reach and (delta.length() < point_blank or unit(delta).dot(aim) > KATANA_FORWARD_DOT)


class Combat:
    """Own the active targets and projectiles for one attempt."""
    def __init__(self, enemies, walls, audio):
        self.enemies = enemies
        self.walls = walls
        self.audio = audio
        self.bullets = []

    def attack(self, p, reach, mouse, effects):
        if p.attack_cd > 0:
            return
        aim = unit(V(mouse)-p.pos)
        if aim.length_squared():
            p.aim = aim
        p.slash, p.attack_cd = SLASH_DURATION, ATTACK_COOLDOWN
        effects.slash_aim = V(p.aim)
        self.audio.play('slash')
        hit = parried = blocked = False
        for e in self.enemies[:]:
            delta = e.pos-p.pos
            if within_swing(delta, p.aim, reach, KATANA_POINT_BLANK) and clear_path(p.pos,e.pos,self.walls):
                if e.blocks(p.pos):
                    effects.burst(e.pos+unit(p.pos-e.pos)*20, WHITE)
                    blocked = True
                    continue
                self.enemies.remove(e)
                effects.burst(e.pos, PINK)
                hit = True
        for b in self.bullets[:]:
            delta = b.pos-p.pos
            if within_swing(delta, p.aim, reach, PARRY_POINT_BLANK) and clear_path(p.pos, b.pos, self.walls):
                self.bullets.remove(b)
                effects.burst(b.pos, CYAN)
                parried = True
        if parried or blocked:
            self.audio.play('parry')
            effects.impact(2)
        if hit:
            self.audio.play('kill')
            effects.impact(4)
            effects.hitstop = HITSTOP

    def update(self, dt, player_pos, invulnerable) -> HitSource | None:
        bullet_count = len(self.bullets)
        for e in self.enemies:
            if e.update(dt,player_pos,self.walls,self.bullets) and not invulnerable:
                return HitSource.MELEE
        if len(self.bullets) > bullet_count:
            self.audio.play('shot')
        target = player_hitbox(player_pos)
        for b in self.bullets[:]:
            old = V(b.pos)
            b.update(dt)
            wall = first_wall_impact(old, b.pos, self.walls)
            hit = target.clipline(old, b.pos)
            # Cover wins ties. A player hit before the wall also counts on a
            # frame where the projectile would otherwise leave the arena.
            if hit and ARENA.collidepoint(hit[0]) and old.distance_squared_to(hit[0]) < wall:
                self.bullets.remove(b)
                if not invulnerable:
                    return HitSource.PROJECTILE
            elif wall != float('inf') or not ARENA.collidepoint(b.pos):
                self.bullets.remove(b)
        return None
