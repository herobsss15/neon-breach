"""NEON//BREACH - demo 2D. Pygame, Python 3.12."""
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path
import pygame as pg

W, H = 960, 600
V = pg.Vector2
CYAN, PINK, WHITE = (42, 240, 220), (255, 65, 115), (230, 240, 250)
ROOT = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
ARENA = pg.Rect(24, 86, W-48, H-110)
WALLS = [pg.Rect(245, 185, 75, 145), pg.Rect(640, 340, 75, 145), pg.Rect(435, 275, 90, 50)]
EXIT = pg.Rect(854, 104, 64, 70)


@dataclass(frozen=True)
class Difficulty:
    name: str
    katana_range: float = 1.0
    enemy_speed: float = 1.0
    bullet_speed: float = 1.0
    fire_rate: float = 1.0
    dash_cooldown: float = 1.0
    focus_drain: float = 1.0


DIFFICULTIES = {
    pg.K_1: Difficulty('Edgerunner (Facil)'),
    pg.K_2: Difficulty('Samurai (Medio)', katana_range=.75, enemy_speed=1.25,
                       bullet_speed=1.20, fire_rate=1.25, dash_cooldown=1.15, focus_drain=1.20),
    pg.K_3: Difficulty('Ghostrunner (Dificil)', katana_range=.50, enemy_speed=1.60,
                       bullet_speed=1.50, fire_rate=1.60, dash_cooldown=1.40, focus_drain=1.50),
}


def unit(v):
    return v.normalize() if v.length_squared() else V()


def move(pos, delta, radius):
    # Resolve each axis independently to allow sliding along walls.
    for axis in (0, 1):
        candidate = V(pos)
        candidate[axis] += delta[axis]
        candidate.x = max(ARENA.left+radius, min(ARENA.right-radius, candidate.x))
        candidate.y = max(ARENA.top+radius, min(ARENA.bottom-radius, candidate.y))
        box = pg.Rect(0, 0, radius*2, radius*2)
        box.center = candidate
        if not any(box.colliderect(w) for w in WALLS):
            pos = candidate
    return pos


def clear_path(a, b):
    return not any(w.clipline(a, b) for w in WALLS)


class Player:
    def __init__(self, difficulty):
        self.pos = V(100, 480)
        self.aim = V(1, 0)
        self.dash_dir = V(1, 0)
        self.dash = self.cooldown = self.slash = self.attack_cd = 0.0
        self.focus = 1.0
        self.dash_cooldown = .90 * difficulty.dash_cooldown

    def update(self, dt, keys, mouse):
        aim = unit(V(mouse)-self.pos)
        if aim.length_squared():
            self.aim = aim
        direction = unit(V(keys[pg.K_d]-keys[pg.K_a], keys[pg.K_s]-keys[pg.K_w]))
        self.cooldown = max(0, self.cooldown-dt)
        self.attack_cd = max(0, self.attack_cd-dt)
        self.slash = max(0, self.slash-dt)
        if self.dash > 0:
            self.pos = move(self.pos, self.dash_dir*780*dt, 12)
            self.dash = max(0, self.dash-dt)
        else:
            self.pos = move(self.pos, direction*245*dt, 12)

    def start_dash(self, keys):
        if self.cooldown <= 0:
            direction = unit(V(keys[pg.K_d]-keys[pg.K_a], keys[pg.K_s]-keys[pg.K_w]))
            self.dash_dir = direction if direction.length_squared() else self.aim
            self.dash, self.cooldown = .20, self.dash_cooldown


class Enemy:
    def __init__(self, x, y, delay, difficulty):
        self.pos = V(x, y)
        self.timer = delay / difficulty.fire_rate
        self.shot_interval = 1.4 / difficulty.fire_rate
        self.speed = 65 * difficulty.enemy_speed
        self.bullet_speed = 310 * difficulty.bullet_speed

    def update(self, dt, player, bullets):
        delta = player.pos-self.pos
        if delta.length() > 180:
            self.pos = move(self.pos, unit(delta)*self.speed*dt, 14)
        self.timer -= dt
        if self.timer <= 0 and clear_path(self.pos, player.pos):
            bullets.append(Bullet(self.pos + unit(delta)*18, unit(delta)*self.bullet_speed))
            self.timer = self.shot_interval


class Bullet:
    def __init__(self, pos, vel):
        self.pos, self.vel = V(pos), V(vel)

    def update(self, dt):
        old = V(self.pos)
        self.pos += self.vel*dt
        return ARENA.collidepoint(self.pos) and clear_path(old, self.pos)


class Game:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((W,H))
        pg.display.set_caption('NEON//BREACH')
        self.clock = pg.time.Clock()
        self.font = pg.font.SysFont('consolas', 20)
        self.big = pg.font.SysFont('consolas', 64, bold=True)
        self.small = pg.font.SysFont('consolas', 16)
        self.state = 'menu'
        self.difficulty = DIFFICULTIES[pg.K_1]
        self.reset()
        try:
            pg.mixer.music.load(str(ROOT/'assets'/'Level3.mp3'))
            pg.mixer.music.set_volume(.20)
            pg.mixer.music.play(-1)
        except (pg.error, OSError):
            pass

    def reset(self):
        self.player = Player(self.difficulty)
        self.enemies = [Enemy(x,y,d,self.difficulty) for x,y,d in [(160,130,1.3),(390,145,2.1),(580,145,2.8),(810,270,3.3),(410,470,1.9),(820,490,2.5)]]
        self.bullets = []
        self.particles = []
        self.elapsed = 0
        self.slow = False

    def attack(self):
        p = self.player
        if p.attack_cd > 0:
            return
        aim = unit(V(pg.mouse.get_pos())-p.pos)
        if aim.length_squared():
            p.aim = aim
        p.slash, p.attack_cd = .16, .28
        reach = 100 * self.difficulty.katana_range
        for e in self.enemies[:]:
            delta = e.pos-p.pos
            if delta.length() < reach and (delta.length() < 20 or unit(delta).dot(p.aim) > .25) and clear_path(p.pos,e.pos):
                self.enemies.remove(e)
                self.burst(e.pos, PINK)
        for b in self.bullets[:]:
            delta = b.pos-p.pos
            if delta.length() < reach and (delta.length() < 15 or unit(delta).dot(p.aim) > .25):
                self.bullets.remove(b)
                self.burst(b.pos, CYAN)

    def burst(self,pos,color):
        for _ in range(14):
            self.particles.append([V(pos), V(random.uniform(-1,1),random.uniform(-1,1))*150,.35,color])

    def update(self,dt):
        p = self.player
        keys = pg.key.get_pressed()
        self.slow = bool(keys[pg.K_SPACE] and p.focus > .01)
        p.focus = max(0,p.focus-dt*.58*self.difficulty.focus_drain) if self.slow else min(1,p.focus+dt*.20)
        world_dt = dt*(.30 if self.slow else 1)
        self.elapsed += dt
        was_dashing = p.dash > 0
        p.update(dt,keys,pg.mouse.get_pos())
        for e in self.enemies:
            e.update(world_dt,p,self.bullets)
        for b in self.bullets[:]:
            old = V(b.pos)
            if not b.update(world_dt):
                self.bullets.remove(b)
                continue
            # Segment collision avoids bullets tunneling through the player.
            target = pg.Rect(0,0,24,24); target.center = p.pos
            if target.clipline(old,b.pos):
                self.bullets.remove(b)
                if not was_dashing and p.dash <= 0:
                    self.state = 'lost'
                    self.burst(p.pos,CYAN)
                    return
        if not self.enemies and EXIT.collidepoint(p.pos):
            self.state = 'won'
        for part in self.particles[:]:
            part[0] += part[1]*dt; part[2] -= dt
            if part[2] <= 0: self.particles.remove(part)

    def text(self, value, x, y, color=WHITE, font=None, center=False):
        img = (font or self.font).render(value,True,color)
        self.screen.blit(img,img.get_rect(center=(x,y)) if center else (x,y))

    def draw(self):
        s = self.screen
        s.fill((9,13,24))
        for x in range(24,W-23,32): pg.draw.line(s,(21,32,48),(x,86),(x,H-24))
        for y in range(86,H-23,32): pg.draw.line(s,(21,32,48),(24,y),(W-24,y))
        pg.draw.rect(s,(65,90,115),ARENA,2)
        for wall in WALLS:
            pg.draw.rect(s,(30,42,61),wall,border_radius=4)
            pg.draw.rect(s,(85,110,140),wall,2,border_radius=4)
        gate_color = CYAN if not self.enemies else (95,45,65)
        pg.draw.rect(s,gate_color,EXIT,3)
        self.text('EXIT',EXIT.centerx,EXIT.centery,gate_color,self.small,True)
        for e in self.enemies:
            d = unit(self.player.pos-e.pos)
            pg.draw.circle(s,(70,22,42),e.pos,18)
            pg.draw.circle(s,PINK,e.pos,14,2)
            pg.draw.line(s,PINK,e.pos,e.pos+d*23,5)
            if e.timer < .25: pg.draw.circle(s,(255,210,100),e.pos,20,1)
        for b in self.bullets:
            pg.draw.line(s,PINK,b.pos-unit(b.vel)*12,b.pos,3)
            pg.draw.circle(s,(255,210,180),b.pos,4)
        p = self.player
        if p.dash > 0:
            pg.draw.line(s,(30,110,130),p.pos-p.dash_dir*65,p.pos,12)
        pg.draw.circle(s,(15,65,80),p.pos,15)
        pg.draw.circle(s,CYAN,p.pos,12,2)
        pg.draw.line(s,WHITE,p.pos+p.aim*9,p.pos+p.aim*29,3)
        if p.slash > 0:
            slash_radius = 92 * self.difficulty.katana_range
            points = [p.pos]+[p.pos+p.aim.rotate(a)*slash_radius for a in range(-75,76,5)]
            overlay = pg.Surface((W,H),pg.SRCALPHA)
            pg.draw.polygon(overlay,(*CYAN,65),points)
            pg.draw.lines(overlay,(*CYAN,230),False,points[1:],4)
            s.blit(overlay,(0,0))
        for pos,vel,life,color in self.particles: pg.draw.circle(s,color,pos,3)
        pg.draw.rect(s,(15,22,37),(0,0,W,75))
        self.text('NEON//BREACH',24,13,CYAN)
        self.text(f'ALVOS: {len(self.enemies)}   TEMPO: {self.elapsed:05.1f}s',310,13)
        self.text('DASH',24,47,WHITE,self.small)
        self.text('FOCO',310,47,WHITE,self.small)
        for x,ratio in [(90,1-p.cooldown/p.dash_cooldown),(375,p.focus)]:
            pg.draw.rect(s,(48,58,75),(x,49,150,9)); pg.draw.rect(s,CYAN,(x,49,int(150*max(0,min(1,ratio))),9))
        self.text('SAIDA LIBERADA' if not self.enemies else 'VIDA: 1',700,47,CYAN if not self.enemies else PINK,self.small)
        if self.state != 'play':
            overlay = pg.Surface((W,H),pg.SRCALPHA); overlay.fill((4,8,18,225)); s.blit(overlay,(0,0))
            titles={'menu':'NEON//BREACH','difficulty':'DIFICULDADE','briefing':'BRIEFING','lost':'SINAL PERDIDO','won':'BREACH COMPLETE','pause':'PAUSADO'}
            title_y = {'menu': 225, 'difficulty': 190, 'briefing': 120}.get(self.state, 140)
            self.text(titles[self.state],W//2,title_y,PINK if self.state=='lost' else CYAN,self.big,True)
            if self.state=='menu':
                self.text('One blade. One life. No second chances.', W//2, 290, WHITE, self.small, True)
                self.text('ENTER - iniciar', W//2, 375, CYAN, self.font, True)
                self.text('Q - sair', W//2, 415, WHITE, self.small, True)
                lines = []
            elif self.state=='difficulty':
                for i, difficulty in enumerate(DIFFICULTIES.values(), 1):
                    self.text(f'{i} - {difficulty.name}', W//2, 265+i*42, WHITE, self.font, True)
                self.text('ESC - voltar', W//2, 465, WHITE, self.small, True)
                lines = []
            elif self.state=='briefing':
                lines=['Infiltre a corporacao. Elimine 6 guardas. Alcance a saida.', 'WASD - mover  |  Mouse - mirar', 'Clique esquerdo - katana / aparar projeteis', 'SHIFT - dash invulneravel  |  ESPACO - desacelerar', 'ESC - pausar  |  Um tiro pode matar voce.']
                self.text('ENTER - entrar na arena  |  ESC - voltar', W//2, 510, WHITE, self.font, True)
            elif self.state=='pause': lines=['ESC ou ENTER - continuar','R - reiniciar  |  Q - sair']
            else: lines=[f'Tempo: {self.elapsed:.1f}s | Alvos eliminados: {6-len(self.enemies)}/6','ENTER ou R - tentar novamente','M - menu  |  Q - sair']
            for i,line in enumerate(lines): self.text(line,W//2,230+i*38,WHITE,self.font,True)
        pg.display.flip()

    def run(self):
        while True:
            dt=min(self.clock.tick(60)/1000,.033)
            for event in pg.event.get():
                if event.type==pg.QUIT: return
                if event.type==pg.KEYDOWN:
                    k=event.key
                    if self.state!='play' and k==pg.K_q: return
                    if self.state=='difficulty' and k in DIFFICULTIES:
                        self.difficulty = DIFFICULTIES[k]
                        self.state='briefing'
                    elif k==pg.K_ESCAPE:
                        if self.state=='play': self.state='pause'
                        elif self.state=='pause': self.state='play'
                        elif self.state=='briefing': self.state='difficulty'
                        elif self.state=='difficulty': self.state='menu'
                    elif k==pg.K_RETURN and self.state=='menu':
                        self.state='difficulty'
                    elif k==pg.K_RETURN and self.state in ('briefing','pause','lost','won'):
                        if self.state!='pause': self.reset()
                        self.state='play'
                    elif k==pg.K_r and self.state in ('pause','lost','won'):
                        self.reset(); self.state='play'
                    elif k==pg.K_m and self.state in ('lost','won'): self.state='menu'
                    elif k in (pg.K_LSHIFT,pg.K_RSHIFT) and self.state=='play': self.player.start_dash(pg.key.get_pressed())
                if event.type==pg.MOUSEBUTTONDOWN and event.button==1 and self.state=='play': self.attack()
            if self.state=='play': self.update(dt)
            self.draw()


if __name__ == '__main__':
    try: Game().run()
    finally: pg.quit()
