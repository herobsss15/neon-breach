import pygame as pg

from game.difficulty import DEFAULT_DIFFICULTY
from game.settings import ARENA, CYAN, H, PINK, W, WHITE
from game.states import State
from systems.collision import unit
from ui.hud import draw_hud
from ui.screens import draw_screen


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pg.font.SysFont('consolas', 20)
        self.big = pg.font.SysFont('consolas', 64, bold=True)
        self.small = pg.font.SysFont('consolas', 16)

    def text(self, value, x, y, color=WHITE, font=None, center=False):
        img = (font or self.font).render(value, True, color)
        self.screen.blit(img, img.get_rect(center=(x, y)) if center else (x, y))

    def draw(self, campaign, state, selected_difficulty=DEFAULT_DIFFICULTY):
        session = campaign.session
        self.draw_arena(session, state)
        draw_hud(self, session, campaign.level_index)
        if state != State.PLAY:
            draw_screen(self, session, state, campaign.next_level, selected_difficulty)
        pg.display.flip()

    def draw_arena(self, session, state):
        s = self.screen
        s.fill((9,13,24))
        for x in range(24, W-23, 32):
            pg.draw.line(s, (21, 32, 48), (x, 86), (x, H-24))
        for y in range(86, H-23, 32):
            pg.draw.line(s, (21, 32, 48), (24, y), (W-24, y))
        pg.draw.rect(s,(65,90,115),ARENA,2)
        for wall in session.level.walls:
            pg.draw.rect(s,(30,42,61),wall,border_radius=4)
            pg.draw.rect(s,(85,110,140),wall,2,border_radius=4)
        gate_color = CYAN if not session.combat.enemies else (95,45,65)
        gate = session.level.exit
        pg.draw.rect(s,gate_color,gate,3)
        self.text('EXIT',gate.centerx,gate.centery,gate_color,self.small,True)
        for e in session.combat.enemies:
            e.draw(s,session.player.pos,session.level.walls)
        for b in session.combat.bullets:
            pg.draw.line(s,PINK,b.pos-unit(b.vel)*12,b.pos,3)
            pg.draw.circle(s,(255,210,180),b.pos,4)
        p = session.player
        session.effects.draw_player_trails(s, p, session.katana_reach)
        pg.draw.circle(s,(15,65,80),p.pos,15)
        pg.draw.circle(s,CYAN,p.pos,12,2)
        pg.draw.line(s,WHITE,p.pos+p.aim*9,p.pos+p.aim*29,3)
        session.effects.draw_impacts(s, state in (State.PLAY, State.LOST))
