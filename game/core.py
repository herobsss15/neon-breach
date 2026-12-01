import pygame as pg

from game.campaign import Campaign
from game.difficulty import DEFAULT_DIFFICULTY, DIFFICULTIES
from game.settings import FPS, H, MAX_FRAME_TIME, W
from game.states import BACK, RETRY_STATES, State
from systems.audio import Audio
from ui.renderer import Renderer


class Game:
    def __init__(self):
        pg.init()
        self.audio = Audio()
        screen = pg.display.set_mode((W, H))
        pg.display.set_caption('NEON//BREACH')
        self.clock = pg.time.Clock()
        self.renderer = Renderer(screen)
        self.state = State.MENU
        self.selected_difficulty = DEFAULT_DIFFICULTY
        self.campaign = Campaign(self.audio)
        self.audio.start_music()

    def handle_key(self, key: int) -> None:
        if key == pg.K_ESCAPE:
            self.state = BACK.get(self.state, self.state)
        elif key == pg.K_c and self.state == State.MENU:
            self.state = State.CONTROLS
        elif self.state == State.DIFFICULTY and key in DIFFICULTIES:
            self.selected_difficulty = key
        elif key == pg.K_RETURN:
            self.confirm()
        elif key == pg.K_r and self.state in RETRY_STATES:
            self.campaign.retry()
            self.state = State.PLAY
        elif key == pg.K_m and self.state in (*RETRY_STATES, State.DEMO_END):
            self.campaign.rewind()
            self.state = State.MENU
        elif key == pg.K_e and self.state == State.PLAY:
            self.campaign.session.disable_core()
        elif key in (pg.K_LSHIFT, pg.K_RSHIFT) and self.state == State.PLAY:
            self.campaign.session.dash(pg.key.get_pressed())

    def confirm(self) -> None:
        if self.state == State.MENU:
            self.selected_difficulty = DEFAULT_DIFFICULTY
            self.state = State.DIFFICULTY
        elif self.state == State.DIFFICULTY:
            self.campaign.choose_difficulty(self.selected_difficulty)
            self.state = State.PROLOGUE
        elif self.state == State.PROLOGUE:
            self.state = State.BRIEFING
        elif self.state == State.WON:
            if self.campaign.next_level is not None:
                self.state = State.INTERLUDE
            else:
                self.state = State.EPILOGUE
        elif self.state == State.EPILOGUE:
            self.state = State.DEMO_END
        elif self.state == State.DEMO_END:
            self.campaign.rewind()
            self.state = State.MENU
        elif self.state == State.INTERLUDE:
            self.campaign.advance()
            self.state = State.PLAY
        elif self.state in (State.BRIEFING, State.LOST):
            self.campaign.retry()
            self.state = State.PLAY
        elif self.state == State.PAUSE:
            self.state = State.PLAY

    def handle_event(self, event: pg.event.Event) -> bool:
        if event.type == pg.QUIT:
            return False
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_q and self.state != State.PLAY:
                return False
            self.handle_key(event.key)
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1 and self.state == State.PLAY:
            self.campaign.session.attack(pg.mouse.get_pos())
        return True

    def tick(self, dt: float) -> None:
        session = self.campaign.session
        if self.state == State.PLAY:
            keys = pg.key.get_pressed()
            result = session.update(dt, keys, pg.mouse.get_pos(), keys[pg.K_SPACE])
            if result is not None:
                self.state = result
        if self.state in (State.PLAY, State.LOST):
            session.effects.update(dt)

    def run(self):
        while True:
            dt = min(self.clock.tick(FPS)/1000, MAX_FRAME_TIME)
            for event in pg.event.get():
                if not self.handle_event(event):
                    return
            self.tick(dt)
            self.renderer.draw(self.campaign, self.state, self.selected_difficulty, dt)
