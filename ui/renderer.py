import pygame as pg

from game.difficulty import DEFAULT_DIFFICULTY
from game.settings import AMBER, CYAN, PINK, WHITE
from game.states import State
from systems.collision import unit
from ui.arena import ArenaArt, cast_light
from ui.hud import draw_hud
from ui.motion import MenuMotion
from ui.screens import draw_screen


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        mono = 'consolas,dejavusansmono,liberationmono,couriernew'
        self.font = pg.font.SysFont(mono, 20)
        self.big = pg.font.SysFont(mono, 64, bold=True)
        self.logo = pg.font.SysFont('bahnschrift,dejavusans', 68, bold=True)
        self.small = pg.font.SysFont(mono, 16)
        self.compact = pg.font.SysFont(mono, 14)
        self.micro = pg.font.SysFont(mono, 12)
        self.arena = ArenaArt()
        self.motion = MenuMotion()

    def text(self, value, x, y, color=WHITE, font=None, center=False):
        img = (font or self.font).render(value, True, color)
        self.screen.blit(img, img.get_rect(center=(x, y)) if center else (x, y))

    def draw(self, campaign, state, selected_difficulty=DEFAULT_DIFFICULTY, dt=0.0):
        self.motion.update(state, dt)
        session = campaign.session
        self.draw_arena(session, state)
        draw_hud(self, session, campaign.level_index)
        if state != State.PLAY:
            draw_screen(self, session, state, campaign.next_level, selected_difficulty)
        pg.display.flip()

    def draw_arena(self, session, state):
        s = self.screen
        s.blit(self.arena.background(session.level), (0, 0))
        gate_color = CYAN if session.exit_ready else (145,65,90)
        gate = session.level.exit
        self.arena.draw_gate(s, gate, gate_color, self.motion.time)
        self.text('EXIT',gate.centerx,gate.centery,gate_color,self.small,True)
        if session.level.shutdown_terminal is not None:
            self.draw_terminal(session)
        for e in session.combat.enemies:
            e.draw(s,session.player.pos,session.level.walls)
        for b in session.combat.bullets:
            pg.draw.line(s, (113,28,66), b.pos-unit(b.vel)*17, b.pos, 5)
            pg.draw.line(s, PINK, b.pos-unit(b.vel)*12, b.pos, 3)
            pg.draw.circle(s, (255,213,180), b.pos, 4)
            pg.draw.circle(s, WHITE, b.pos, 2)
        p = session.player
        session.effects.draw_player_trails(s, p, session.katana_reach)
        self.draw_runner(p)
        session.effects.draw_impacts(s, state in (State.PLAY, State.LOST))

    def draw_terminal(self, session):
        x, y = session.level.shutdown_terminal
        screen = self.screen
        color = CYAN if session.core_disabled else AMBER
        console = pg.Rect(0, 0, 32, 22)
        console.center = (x, y)
        cast_light(screen, console.center, 42, color)
        pg.draw.rect(screen, (15,24,37), console, border_radius=4)
        pg.draw.rect(screen, color, console, 2, border_radius=4)
        pg.draw.line(screen, color, (x-7, y-3), (x+7, y-3), 2)
        pg.draw.line(screen, color, (x-7, y+3), (x+3, y+3), 2)
        if session.core_disabled:
            label = 'NÚCLEO DESLIGADO'
        elif session.can_disable_core:
            label = 'E - desligar núcleo'
        else:
            label = 'TERMINAL DO NÚCLEO'
        self.text(label, x, y-25, color, self.small, True)

    def draw_runner(self, player):
        screen = self.screen
        pos, aim = player.pos, player.aim
        side = aim.rotate(90)
        cast_light(screen, pos, 36, CYAN)
        armor = (
            pos+aim*13, pos+aim*5+side*12, pos-aim*10+side*9,
            pos-aim*14, pos-aim*10-side*9, pos+aim*5-side*12,
        )
        pg.draw.polygon(screen, (10,34,48), armor)
        pg.draw.polygon(screen, CYAN, armor, 2)
        visor = pos+aim*6
        pg.draw.line(screen, WHITE, visor-side*6, visor+side*6, 3)
        pg.draw.line(screen, CYAN, pos+aim*12, pos+aim*24, 2)
        pg.draw.line(screen, WHITE, pos+aim*24, pos+aim*29, 2)
