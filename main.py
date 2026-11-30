"""NEON//BREACH - demo 2D. Pygame, Python 3.12."""
import math
import random
import sys
from array import array
from dataclasses import dataclass
from pathlib import Path
import pygame as pg

W, H = 960, 600
V = pg.Vector2
CYAN, PINK, WHITE = (42, 240, 220), (255, 65, 115), (230, 240, 250)
AMBER, VIOLET, MINT = (255, 190, 75), (193, 116, 255), (138, 255, 147)
ROOT = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
ARENA = pg.Rect(24, 86, W-48, H-110)
HITSTOP = .045
SHAKE_TIME = .12
AFTERIMAGE_TIME = .14
SPARK_TIME = .26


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
DEFAULT_DIFFICULTY = pg.K_2


def make_sounds():
    # Short pitch sweeps mixed with noise, in the mixer's native PCM format.
    mixer = pg.mixer.get_init()
    if not mixer:
        return {}
    rate, sample_format, channels = mixer
    if sample_format != -16:
        return {}
    sounds = {}
    noise = random.Random(0)
    for name, duration, start, end, texture, volume in (
        ('slash', .10, 730, 180, .65, .18),
        ('shot', .085, 320, 75, .60, .12),
        ('dash', .14, 120, 410, .55, .16),
        ('parry', .12, 1550, 880, .15, .23),
        ('kill', .16, 250, 70, .42, .26),
        ('death', .30, 175, 36, .32, .30),
    ):
        samples = array('h')
        for frame in range(int(rate * duration)):
            t = frame / rate
            progress = t / duration
            phase = math.tau * t * (start + (end - start) * progress / 2)
            signal = math.sin(phase) * (1 - texture) + noise.uniform(-1, 1) * texture
            envelope = min(1, t / .004) * (1 - progress)**2
            samples.extend([int(32767 * volume * envelope * signal)] * channels)
        sounds[name] = pg.mixer.Sound(buffer=samples)
    return sounds


def unit(v):
    return v.normalize() if v.length_squared() else V()


def move(pos, delta, radius, walls):
    # Resolve each axis independently to allow sliding along walls.
    for axis in (0, 1):
        candidate = V(pos)
        candidate[axis] += delta[axis]
        candidate.x = max(ARENA.left+radius, min(ARENA.right-radius, candidate.x))
        candidate.y = max(ARENA.top+radius, min(ARENA.bottom-radius, candidate.y))
        box = pg.Rect(0, 0, radius*2, radius*2)
        box.center = candidate
        if not any(box.colliderect(w) for w in walls):
            pos = candidate
    return pos


def clear_path(a, b, walls):
    return not any(w.clipline(a, b) for w in walls)


def pursuit_direction(pos, target, walls):
    if clear_path(pos, target, walls):
        return unit(target-pos)
    # Look for a corner the enemy can round without its body clipping cover.
    clearance = [wall.inflate(30,30) for wall in walls]
    corners = (V(x,y) for wall in clearance
               for x in (wall.left-2, wall.right+2)
               for y in (wall.top-2, wall.bottom+2))
    waypoint = min(
        (corner for corner in corners if ARENA.inflate(-28,-28).collidepoint(corner)
         and clear_path(pos, corner, clearance) and clear_path(corner, target, clearance)),
        key=lambda corner: pos.distance_to(corner) + corner.distance_to(target),
        default=target,
    )
    return unit(waypoint-pos)


class Player:
    def __init__(self, difficulty, spawn):
        self.pos = V(spawn)
        self.aim = V(1, 0)
        self.dash_dir = V(1, 0)
        self.dash = self.cooldown = self.slash = self.attack_cd = 0.0
        self.focus = 1.0
        self.dash_cooldown = .90 * difficulty.dash_cooldown

    def update(self, dt, keys, mouse, walls):
        aim = unit(V(mouse)-self.pos)
        if aim.length_squared():
            self.aim = aim
        direction = unit(V(keys[pg.K_d]-keys[pg.K_a], keys[pg.K_s]-keys[pg.K_w]))
        self.cooldown = max(0, self.cooldown-dt)
        self.attack_cd = max(0, self.attack_cd-dt)
        self.slash = max(0, self.slash-dt)
        if self.dash > 0:
            self.pos = move(self.pos, self.dash_dir*780*dt, 12, walls)
            self.dash = max(0, self.dash-dt)
        else:
            self.pos = move(self.pos, direction*245*dt, 12, walls)

    def start_dash(self, keys):
        if self.cooldown <= 0:
            direction = unit(V(keys[pg.K_d]-keys[pg.K_a], keys[pg.K_s]-keys[pg.K_w]))
            self.dash_dir = direction if direction.length_squared() else self.aim
            self.dash, self.cooldown = .20, self.dash_cooldown
            return True
        return False


class Enemy:
    color = PINK

    def __init__(self, x, y, delay, difficulty):
        self.pos = V(x, y)
        self.timer = delay / difficulty.fire_rate
        self.shot_interval = 1.4 / difficulty.fire_rate
        self.speed = 65 * difficulty.enemy_speed
        self.bullet_speed = 310 * difficulty.bullet_speed

    def update(self, dt, game):
        delta = game.player.pos-self.pos
        if delta.length() > 180:
            self.pos = move(self.pos, unit(delta)*self.speed*dt, 14, game.level.walls)
        self.timer -= dt
        if self.timer <= 0 and clear_path(self.pos, game.player.pos, game.level.walls):
            self.fire(game, unit(delta))
            self.timer = self.shot_interval

    def fire(self, game, aim):
        # Spawn on the guard's side of cover, even when the muzzle overlaps it.
        muzzle = self.pos + aim*18
        origin = muzzle if clear_path(self.pos, muzzle, game.level.walls) else self.pos
        game.bullets.append(Bullet(origin, aim*self.bullet_speed))

    def blocks(self, _attacker_pos):
        return False

    def draw(self, surface, game):
        aim = unit(game.player.pos-self.pos)
        pg.draw.circle(surface,(70,22,42),self.pos,18)
        pg.draw.circle(surface,self.color,self.pos,14,2)
        pg.draw.line(surface,self.color,self.pos,self.pos+aim*23,5)
        if self.timer < .25:
            pg.draw.circle(surface,AMBER,self.pos,20,1)


class Ronin(Enemy):
    color = AMBER
    strike_range = 62
    windup_time = .40
    attack_time = 0

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.speed = 105 * difficulty.enemy_speed
        self.shot_interval = .95 / difficulty.fire_rate
        self.aim = V(-1, 0)
        self.windup = 0.0
        self.rush = 0.0

    def update(self, dt, game):
        player, walls = game.player, game.level.walls
        target = game.player_hitbox()
        if self.rush > 0:
            old = self.pos
            travel = self.aim*460*min(dt, self.rush)
            destination = move(old, travel, 14, walls)
            if destination.distance_squared_to(old + travel) > .001:
                self.rush = 0
                return False
            self.pos = destination
            self.rush = max(0, self.rush-dt)
            return (target.inflate(14,14).clipline(old, self.pos)
                    and clear_path(self.pos, player.pos, walls))
        if self.windup > 0:
            self.windup = max(0, self.windup-dt)
            if self.windup == 0:
                self.timer = self.shot_interval
                self.rush = self.attack_time
                if not self.rush:
                    tip = self.pos + self.aim*self.strike_range
                    return target.clipline(self.pos, tip) and clear_path(self.pos, player.pos, walls)
            return False

        delta = player.pos-self.pos
        self.aim = unit(delta) or self.aim
        self.timer -= dt
        if self.timer <= 0 and delta.length() <= self.strike_range and clear_path(self.pos, player.pos, walls):
            self.windup = self.windup_time
        elif delta.length() > 36:
            direction = pursuit_direction(self.pos, player.pos, walls)
            self.pos = move(self.pos, direction*self.speed*dt, 14, walls)
        return False

    def draw(self, surface, game):
        side = self.aim.rotate(90)
        points = (self.pos+self.aim*17, self.pos-self.aim*10+side*12, self.pos-self.aim*10-side*12)
        pg.draw.polygon(surface,self.color,points,2)
        if self.windup or self.rush:
            end = trace(self.pos, self.aim, self.strike_range, game.level.walls)
            pg.draw.line(surface,AMBER if self.windup else WHITE,self.pos,end,2)


class Hunter(Ronin):
    color = MINT
    strike_range = 138
    windup_time = .42
    attack_time = .30

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.speed = 118 * difficulty.enemy_speed
        self.shot_interval = 1.25 / difficulty.fire_rate

    def draw(self, surface, game):
        super().draw(surface, game)
        pg.draw.circle(surface,self.color,self.pos,20,1)


def trace(origin, direction, distance, walls):
    end = origin + direction*distance
    for wall in walls:
        clipped = wall.clipline(origin, end)
        if clipped:
            end = V(clipped[0])
    return end


class Sentinel(Enemy):
    color = VIOLET
    windup_time = .58

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.bullet_speed = 465 * difficulty.bullet_speed
        self.shot_interval = 1.75 / difficulty.fire_rate
        self.aim = V(-1, 0)
        self.windup = 0.0

    def update(self, dt, game):
        if self.windup > 0:
            self.windup = max(0, self.windup-dt)
            if self.windup == 0:
                self.fire(game, self.aim)
                self.timer = self.shot_interval
            return
        delta = game.player.pos-self.pos
        self.aim = unit(delta) or self.aim
        self.timer -= dt
        if self.timer <= 0 and clear_path(self.pos, game.player.pos, game.level.walls):
            self.windup = self.windup_time

    def draw(self, surface, game):
        if self.windup:
            edge = ARENA.clipline(self.pos, self.pos + self.aim*1200)[-1]
            target = trace(self.pos, self.aim, V(edge).distance_to(self.pos), game.level.walls)
            pg.draw.line(surface,self.color,self.pos,target,1)
        side = self.aim.rotate(90)
        points = (self.pos+self.aim*18, self.pos+side*12, self.pos-self.aim*18, self.pos-side*12)
        pg.draw.polygon(surface,self.color,points,2)


class Bulwark(Enemy):
    color = CYAN
    guard_angle = 60

    def __init__(self, x, y, delay, difficulty):
        super().__init__(x, y, delay, difficulty)
        self.facing = V(-1, 0)
        self.turn_speed = 125 * difficulty.enemy_speed

    def update(self, dt, game):
        delta = game.player.pos-self.pos
        if delta.length_squared():
            angle = (self.facing.angle_to(delta) + 180) % 360 - 180
            limit = self.turn_speed*dt
            self.facing.rotate_ip(max(-limit, min(limit, angle)))
        super().update(dt, game)

    def blocks(self, attacker_pos):
        approach = unit(attacker_pos-self.pos)
        return approach.dot(self.facing) >= math.cos(math.radians(self.guard_angle))

    def draw(self, surface, game):
        super().draw(surface, game)
        arc = [self.pos+self.facing.rotate(angle)*20 for angle in range(-self.guard_angle,self.guard_angle+1,10)]
        pg.draw.lines(surface,self.color,False,arc,4)


class Bullet:
    def __init__(self, pos, vel):
        self.pos, self.vel = V(pos), V(vel)

    def update(self, dt, walls):
        old = V(self.pos)
        self.pos += self.vel*dt
        return ARENA.collidepoint(self.pos) and clear_path(old, self.pos, walls)


@dataclass(frozen=True)
class Level:
    name: str
    spawn: tuple
    walls: tuple
    exit: pg.Rect
    enemies: tuple
    hint: str


LEVELS = (
    Level(
        'Corporate Breach', (100, 480),
        (pg.Rect(245,185,75,145), pg.Rect(640,340,75,145), pg.Rect(435,275,90,50)),
        pg.Rect(854,104,64,70),
        ((Enemy,160,130,1.3), (Enemy,390,145,2.1), (Enemy,580,145,2.8),
         (Enemy,810,270,3.3), (Enemy,410,470,1.9), (Enemy,820,490,2.5)),
        '',
    ),
    Level(
        'Security Lockdown', (105, 480),
        (pg.Rect(280,155,60,185), pg.Rect(465,350,150,55), pg.Rect(695,225,55,110)),
        pg.Rect(854,104,64,70),
        ((Enemy,145,160,1.5), (Enemy,540,475,2.2), (Enemy,800,370,2.8),
         (Ronin,385,455,.9), (Ronin,575,230,1.7), (Sentinel,840,155,2.6)),
        'Ronin sinaliza a investida da lamina. Sentinel marca o tiro com laser.',
    ),
    Level(
        'Containment Grid', (95, 150),
        (pg.Rect(215,205,70,215), pg.Rect(415,133,170,55), pg.Rect(470,350,65,155),
         pg.Rect(710,250,65,120)),
        pg.Rect(854,432,64,70),
        ((Enemy,150,480,1.4), (Enemy,680,450,2.2), (Ronin,330,130,.8),
         (Ronin,370,455,1.2), (Ronin,720,155,1.8), (Sentinel,855,125,2.3),
         (Bulwark,805,445,2.7)),
        'Bulwark bloqueia pela frente. Use o dash para mudar o angulo.',
    ),
    Level(
        'Executive Override', (100, 480),
        (pg.Rect(225,190,135,50), pg.Rect(395,320,60,145), pg.Rect(545,190,65,145),
         pg.Rect(730,350,135,50)),
        pg.Rect(854,104,64,70),
        ((Enemy,140,140,1.4), (Enemy,555,475,2.2), (Ronin,335,415,.8),
         (Sentinel,795,130,2.8), (Bulwark,805,475,2.5),
         (Hunter,495,140,1.5), (Hunter,780,260,2.7)),
        'Hunter trava a direcao antes do dash. Saia da linha da investida.',
    ),
)


class Game:
    def __init__(self):
        pg.init()
        self.sounds = make_sounds()
        self.screen = pg.display.set_mode((W,H))
        pg.display.set_caption('NEON//BREACH')
        self.clock = pg.time.Clock()
        self.font = pg.font.SysFont('consolas', 20)
        self.big = pg.font.SysFont('consolas', 64, bold=True)
        self.small = pg.font.SysFont('consolas', 16)
        self.state = 'menu'
        self.difficulty = DIFFICULTIES[DEFAULT_DIFFICULTY]
        self.level_index = 0
        self.reset()
        try:
            pg.mixer.music.load(str(ROOT/'assets'/'Level3.mp3'))
            pg.mixer.music.set_volume(.20)
            pg.mixer.music.play(-1)
        except (pg.error, OSError):
            pass

    @property
    def level(self):
        return LEVELS[self.level_index]

    def reset(self):
        self.player = Player(self.difficulty, self.level.spawn)
        self.enemies = [kind(x,y,delay,self.difficulty) for kind,x,y,delay in self.level.enemies]
        self.bullets = []
        self.particles = []
        self.afterimages = []
        self.slash_aim = V(self.player.aim)
        self.hitstop = 0.0
        self.shake = 0.0
        self.shake_strength = 0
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
        self.slash_aim = V(p.aim)
        self.play_sound('slash')
        reach = 100 * self.difficulty.katana_range
        hit = parried = blocked = False
        for e in self.enemies[:]:
            delta = e.pos-p.pos
            if delta.length() < reach and (delta.length() < 20 or unit(delta).dot(p.aim) > .25) and clear_path(p.pos,e.pos,self.level.walls):
                if e.blocks(p.pos):
                    self.burst(e.pos+unit(p.pos-e.pos)*20, WHITE)
                    blocked = True
                    continue
                self.enemies.remove(e)
                self.burst(e.pos, PINK)
                hit = True
        for b in self.bullets[:]:
            delta = b.pos-p.pos
            if delta.length() < reach and (delta.length() < 15 or unit(delta).dot(p.aim) > .25):
                self.bullets.remove(b)
                self.burst(b.pos, CYAN)
                parried = True
        if parried or blocked:
            self.play_sound('parry')
            self.impact(2)
        if hit:
            self.play_sound('kill')
            self.impact(4)
            self.hitstop = HITSTOP

    def play_sound(self, name):
        sound = self.sounds.get(name)
        if sound:
            sound.play()

    def impact(self, strength):
        self.shake = SHAKE_TIME
        self.shake_strength = strength

    def burst(self,pos,color):
        for _ in range(14):
            velocity = V(1, 0).rotate(random.uniform(0, 360)) * random.uniform(80, 240)
            self.particles.append((V(pos), velocity, SPARK_TIME, color))

    def update_effects(self, dt):
        self.shake = max(0, self.shake - dt)
        self.particles = [(pos + vel*dt, vel, life-dt, color)
                          for pos, vel, life, color in self.particles if life > dt]
        self.afterimages = [(pos, aim, life-dt)
                            for pos, aim, life in self.afterimages if life > dt]

    def player_hitbox(self):
        target = pg.Rect(0,0,24,24)
        target.center = self.player.pos
        return target

    def lose(self):
        self.state = 'lost'
        self.burst(self.player.pos,CYAN)
        self.play_sound('death')
        self.impact(5)

    def update(self,dt):
        frozen = min(self.hitstop, dt)
        self.hitstop -= frozen
        dt -= frozen
        if dt <= 0:
            return
        p = self.player
        keys = pg.key.get_pressed()
        self.slow = bool(keys[pg.K_SPACE] and p.focus > .01)
        p.focus = max(0,p.focus-dt*.58*self.difficulty.focus_drain) if self.slow else min(1,p.focus+dt*.20)
        world_dt = dt*(.30 if self.slow else 1)
        self.elapsed += dt
        was_dashing = p.dash > 0
        previous_pos = p.pos
        p.update(dt,keys,pg.mouse.get_pos(),self.level.walls)
        invulnerable = was_dashing or p.dash > 0
        if was_dashing and p.pos != previous_pos:
            if not self.afterimages or previous_pos.distance_squared_to(self.afterimages[-1][0]) >= 64:
                self.afterimages.append((previous_pos, V(p.aim), AFTERIMAGE_TIME))
        bullet_count = len(self.bullets)
        for e in self.enemies:
            if e.update(world_dt,self) and not invulnerable:
                self.lose()
                return
        if len(self.bullets) > bullet_count:
            self.play_sound('shot')
        target = self.player_hitbox()
        for b in self.bullets[:]:
            old = V(b.pos)
            if not b.update(world_dt,self.level.walls):
                self.bullets.remove(b)
                continue
            # Segment collision avoids bullets tunneling through the player.
            if target.clipline(old,b.pos):
                self.bullets.remove(b)
                if not invulnerable:
                    self.lose()
                    return
        if not self.enemies and self.level.exit.collidepoint(p.pos):
            self.state = 'won'

    def text(self, value, x, y, color=WHITE, font=None, center=False):
        img = (font or self.font).render(value,True,color)
        self.screen.blit(img,img.get_rect(center=(x,y)) if center else (x,y))

    def draw(self):
        s = self.screen
        s.fill((9,13,24))
        for x in range(24,W-23,32): pg.draw.line(s,(21,32,48),(x,86),(x,H-24))
        for y in range(86,H-23,32): pg.draw.line(s,(21,32,48),(24,y),(W-24,y))
        pg.draw.rect(s,(65,90,115),ARENA,2)
        for wall in self.level.walls:
            pg.draw.rect(s,(30,42,61),wall,border_radius=4)
            pg.draw.rect(s,(85,110,140),wall,2,border_radius=4)
        gate_color = CYAN if not self.enemies else (95,45,65)
        gate = self.level.exit
        pg.draw.rect(s,gate_color,gate,3)
        self.text('EXIT',gate.centerx,gate.centery,gate_color,self.small,True)
        for e in self.enemies:
            e.draw(s,self)
        for b in self.bullets:
            pg.draw.line(s,PINK,b.pos-unit(b.vel)*12,b.pos,3)
            pg.draw.circle(s,(255,210,180),b.pos,4)
        p = self.player
        if self.afterimages or p.slash > 0:
            effects = pg.Surface((W,H),pg.SRCALPHA)
            for pos, aim, life in self.afterimages:
                alpha = int(125 * life / AFTERIMAGE_TIME)
                pg.draw.circle(effects,(*CYAN,alpha),pos,12,2)
                pg.draw.line(effects,(*CYAN,alpha),pos+aim*9,pos+aim*29,3)
            if p.slash > 0:
                fade = p.slash / .16
                radius = 100 * self.difficulty.katana_range
                tip_angle = 75 - 110 * fade
                angles = [tip_angle - step*5 for step in range(9)]
                trail = [p.pos + self.slash_aim.rotate(angle)*radius for angle in angles]
                pg.draw.lines(effects,(*CYAN,int(95*fade)),False,trail,10)
                pg.draw.lines(effects,(*CYAN,int(220*fade)),False,trail,4)
                pg.draw.lines(effects,(*WHITE,int(255*fade)),False,trail[:3],2)
            s.blit(effects,(0,0))
        pg.draw.circle(s,(15,65,80),p.pos,15)
        pg.draw.circle(s,CYAN,p.pos,12,2)
        pg.draw.line(s,WHITE,p.pos+p.aim*9,p.pos+p.aim*29,3)
        for pos, vel, life, color in self.particles:
            fade = life / SPARK_TIME
            spark = tuple(int(component * fade) for component in color)
            pg.draw.line(s,spark,pos,pos-vel*.04*fade,2)
        if self.shake > 0 and self.state in ('play', 'lost'):
            strength = self.shake_strength * self.shake / SHAKE_TIME
            age = SHAKE_TIME - self.shake
            offset = (round(math.cos(age*130)*strength), round(math.sin(age*170)*strength))
            scene = s.copy()
            s.fill((9,13,24))
            s.blit(scene,offset)
        pg.draw.rect(s,(15,22,37),(0,0,W,75))
        self.text(f'{self.level_index+1:02} / {self.level.name.upper()}',24,13,CYAN,self.small)
        self.text(f'ALVOS: {len(self.enemies)}   TEMPO: {self.elapsed:05.1f}s',350,13)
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
                for i, (key, difficulty) in enumerate(DIFFICULTIES.items(), 1):
                    default = key == DEFAULT_DIFFICULTY
                    label = f'{i} - {difficulty.name}' + (' [padrao]' if default else '')
                    self.text(label, W//2, 265+i*42, CYAN if default else WHITE, self.font, True)
                self.text('ENTER - Samurai', W//2, 430, CYAN, self.small, True)
                self.text('ESC - voltar', W//2, 465, WHITE, self.small, True)
                lines = []
            elif self.state=='briefing':
                lines=['Infiltre a corporacao. Elimine 6 guardas. Alcance a saida.', 'WASD - mover  |  Mouse - mirar', 'Clique esquerdo - katana / aparar projeteis', 'SHIFT - dash invulneravel  |  ESPACO - desacelerar', 'ESC - pausar  |  Um tiro pode matar voce.']
                self.text('ENTER - entrar na arena  |  ESC - voltar', W//2, 510, WHITE, self.font, True)
            elif self.state=='pause': lines=['ESC ou ENTER - continuar','R - reiniciar fase  |  Q - sair']
            else:
                total = len(self.level.enemies)
                lines = [f'Tempo: {self.elapsed:.1f}s | Alvos eliminados: {total-len(self.enemies)}/{total}']
                if self.state == 'won' and self.level_index + 1 < len(LEVELS):
                    next_level = LEVELS[self.level_index+1]
                    lines.extend([
                        f'Proxima fase: {next_level.name}',
                        next_level.hint,
                        'ENTER - avancar  |  R - repetir fase',
                    ])
                elif self.state == 'won':
                    lines.extend(['Campanha concluida', 'ENTER ou R - repetir fase'])
                else:
                    lines.append('ENTER ou R - tentar novamente')
                lines.append('M - menu  |  Q - sair')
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
                    if self.state=='difficulty' and (k in DIFFICULTIES or k==pg.K_RETURN):
                        self.difficulty = DIFFICULTIES[DEFAULT_DIFFICULTY if k==pg.K_RETURN else k]
                        self.state='briefing'
                    elif k==pg.K_ESCAPE:
                        if self.state=='play': self.state='pause'
                        elif self.state=='pause': self.state='play'
                        elif self.state=='briefing': self.state='difficulty'
                        elif self.state=='difficulty': self.state='menu'
                    elif k==pg.K_RETURN and self.state=='menu':
                        self.state='difficulty'
                    elif k==pg.K_RETURN and self.state in ('briefing','pause','lost','won'):
                        if self.state=='won' and self.level_index + 1 < len(LEVELS):
                            self.level_index += 1
                        if self.state!='pause': self.reset()
                        self.state='play'
                    elif k==pg.K_r and self.state in ('pause','lost','won'):
                        self.reset(); self.state='play'
                    elif k==pg.K_m and self.state in ('lost','won'):
                        self.level_index = 0
                        self.reset()
                        self.state='menu'
                    elif k in (pg.K_LSHIFT,pg.K_RSHIFT) and self.state=='play':
                        if self.player.start_dash(pg.key.get_pressed()):
                            self.play_sound('dash')
                if event.type==pg.MOUSEBUTTONDOWN and event.button==1 and self.state=='play': self.attack()
            if self.state=='play': self.update(dt)
            if self.state in ('play', 'lost'): self.update_effects(dt)
            self.draw()


if __name__ == '__main__':
    try: Game().run()
    finally: pg.quit()
