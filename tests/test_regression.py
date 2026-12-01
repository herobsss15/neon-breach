import hashlib
import json
import os
import unittest
from collections import Counter
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame as pg

from entities.bullet import Bullet
from entities.enemies.bulwark import Bulwark
from entities.enemies.enforcer import Enforcer
from entities.enemies.hunter import Hunter
from entities.enemies.ronin import Ronin
from entities.enemies.sentinel import Sentinel
from game.core import Game
from game.difficulty import DEFAULT_DIFFICULTY, DIFFICULTIES
from game.settings import HITSTOP, ROOT
from game.states import State
from levels import LEVELS
from systems.audio import Audio
from systems.combat import HitSource

V = pg.Vector2


def simulation_frame(state, player, enemies, bullets):
    def vector(value):
        return [round(component, 8) for component in value]

    return [
        str(state), vector(player.pos), round(player.focus, 8), round(player.cooldown, 8),
        [[vector(enemy.pos), round(enemy.timer, 8)] for enemy in enemies],
        [[vector(bullet.pos), vector(bullet.vel)] for bullet in bullets],
    ]


def trace_digest(frames):
    return hashlib.sha256(json.dumps(frames, separators=(',', ':')).encode()).hexdigest()


# Replay recorded from the v0.1 source at 4125dce, using the same 480 updates.
V01_CORPORATE_BREACH_TRACE = 'e217b0e1a7aa76956e2cce13615200b38527527b9de88bc178f6f29393cbe32d'


class GameRegressionTests(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.addCleanup(pg.quit)
        self.keys = [False] * 512

    @property
    def session(self):
        return self.game.campaign.session

    def press(self, *keys):
        for key in keys:
            self.assertTrue(self.game.handle_event(pg.event.Event(pg.KEYDOWN, key=key)))

    def start(self, key=DEFAULT_DIFFICULTY):
        self.press(pg.K_RETURN, key, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
        self.assertEqual(self.game.state, State.PLAY)

    def update(self, dt=.016):
        with patch.object(pg.key, 'get_pressed', return_value=self.keys):
            self.game.tick(dt)

    def attack(self, origin, target):
        self.session.player.pos = V(origin)
        self.session.player.attack_cd = 0
        self.session.attack(target)

    def test_corporate_breach_matches_v01_for_480_frames(self):
        self.start(pg.K_1)
        self.keys[pg.K_SPACE] = True
        self.session.player.start_dash(self.keys)
        frames = []
        for _ in range(480):
            self.game.state = self.session.update(.016, self.keys, (510, 440), True) or self.game.state
            frames.append(simulation_frame(
                self.game.state, self.session.player, self.session.combat.enemies,
                self.session.combat.bullets,
            ))
        self.assertEqual(trace_digest(frames), V01_CORPORATE_BREACH_TRACE)

    def test_main_menu_controls_are_optional_and_keep_the_briefing(self):
        original = self.session
        self.press(pg.K_c)
        self.assertEqual(self.game.state, State.CONTROLS)
        self.assertIs(self.session, original)
        renderer = self.game.renderer
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        lines = [call.args[0] for call in draw_text.call_args_list]
        self.assertTrue(any(line.startswith('WASD') for line in lines))
        self.assertTrue(any(line.startswith('E —') for line in lines))
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.MENU)
        self.press(pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
        self.assertEqual(self.game.state, State.BRIEFING)

    def test_menu_difficulty_briefing_pause_and_exit(self):
        self.assertEqual(self.game.campaign.difficulty, DIFFICULTIES[DEFAULT_DIFFICULTY])
        self.press(pg.K_3)
        self.assertEqual(self.game.state, State.MENU)
        self.press(pg.K_RETURN)
        self.assertEqual(self.game.state, State.DIFFICULTY)
        self.press(pg.K_ESCAPE, pg.K_RETURN, pg.K_RETURN)
        self.assertEqual(self.game.state, State.PROLOGUE)
        self.press(pg.K_RETURN)
        self.assertEqual(self.game.state, State.BRIEFING)
        self.assertEqual(self.game.campaign.difficulty, DIFFICULTIES[pg.K_2])
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.PROLOGUE)
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.DIFFICULTY)
        self.press(pg.K_1, pg.K_3)
        self.assertEqual(self.game.state, State.DIFFICULTY)
        self.assertEqual(self.game.selected_difficulty, pg.K_3)
        self.assertEqual(self.game.campaign.difficulty, DIFFICULTIES[pg.K_2])
        self.press(pg.K_RETURN)
        self.assertEqual(self.game.state, State.PROLOGUE)
        self.assertEqual(self.game.campaign.difficulty, DIFFICULTIES[pg.K_3])
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.selected_difficulty, pg.K_3)
        self.press(pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
        session = self.session
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.PAUSE)
        self.assertFalse(self.game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_q)))
        self.press(pg.K_RETURN)
        self.assertIs(self.session, session)
        self.press(pg.K_ESCAPE, pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.PLAY)
        self.press(pg.K_q)
        self.assertFalse(self.game.handle_event(pg.event.Event(pg.QUIT)))

    def test_campaign_exit_retry_and_difficulty_persistence(self):
        compositions = (
            {Enforcer: 6}, {Enforcer: 3, Ronin: 2, Sentinel: 1},
            {Enforcer: 2, Ronin: 3, Sentinel: 1, Bulwark: 1},
            {Enforcer: 2, Ronin: 1, Sentinel: 1, Bulwark: 1, Hunter: 2},
        )
        self.start(pg.K_3)
        for index, composition in enumerate(compositions):
            with self.subTest(level=index + 1):
                self.assertIs(self.session.level, LEVELS[index])
                self.assertEqual(self.session.difficulty, DIFFICULTIES[pg.K_3])
                self.assertEqual(Counter(map(type, self.session.combat.enemies)), composition)
                self.session.combat.bullets.append(Bullet(self.session.player.pos, (0, 0)))
                self.update()
                self.assertEqual(self.game.state, State.LOST)
                self.press(pg.K_RETURN)
                self.assertIs(self.session.level, LEVELS[index])
                self.assertEqual(Counter(map(type, self.session.combat.enemies)), composition)
                self.session.player.pos = V(self.session.level.exit.center)
                self.update(.001)
                self.assertEqual(self.game.state, State.PLAY)
                self.session.combat.enemies.clear()
                if self.session.level.shutdown_terminal is not None:
                    self.session.player.pos = V(self.session.level.shutdown_terminal)
                    self.press(pg.K_e)
                    self.session.player.pos = V(self.session.level.exit.center)
                self.update(.001)
                self.assertEqual(self.game.state, State.WON)
                self.game.renderer.draw(self.game.campaign, self.game.state)
                if index == len(compositions) - 1:
                    self.assertIsNone(self.game.campaign.next_level)
                    self.press(pg.K_RETURN)
                    self.assertEqual(self.game.state, State.EPILOGUE)
                    self.press(pg.K_RETURN)
                    self.assertEqual(self.game.state, State.DEMO_END)
                    self.press(pg.K_RETURN)
                    self.assertEqual(self.game.state, State.MENU)
                    self.assertIs(self.session.level, LEVELS[0])
                else:
                    self.press(pg.K_RETURN)
                    self.assertEqual(self.game.state, State.INTERLUDE)
                    self.assertIs(self.session.level, LEVELS[index])
                    self.press(pg.K_ESCAPE)
                    self.assertEqual(self.game.state, State.WON)
                    self.press(pg.K_RETURN, pg.K_RETURN)

    def test_executive_exit_requires_shutting_down_the_core(self):
        self.start()
        for _ in range(3):
            self.game.campaign.advance()
        terminal = self.session.level.shutdown_terminal
        self.session.player.pos = V(terminal)
        self.press(pg.K_e)
        self.assertFalse(self.session.core_disabled)

        self.session.combat.enemies.clear()
        self.session.player.pos = V(self.session.level.exit.center)
        self.press(pg.K_e)
        self.update()
        self.assertEqual(self.game.state, State.PLAY)
        self.assertFalse(self.session.exit_ready)

        self.session.player.pos = V(terminal)
        self.press(pg.K_ESCAPE, pg.K_e)
        self.assertFalse(self.session.core_disabled)
        self.press(pg.K_ESCAPE, pg.K_e)
        self.assertTrue(self.session.exit_ready)
        self.assertEqual(self.game.state, State.PLAY)
        self.session.player.pos = V(self.session.level.exit.center)
        self.update()
        self.assertEqual(self.game.state, State.WON)
        self.press(pg.K_r)
        self.assertFalse(self.session.core_disabled)
        self.assertFalse(self.session.exit_ready)

    def test_pause_can_return_to_the_main_menu(self):
        self.start(pg.K_3)
        self.game.campaign.advance()
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.PAUSE)
        renderer = self.game.renderer
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        self.assertTrue(any('M - voltar ao menu' in call.args[0]
                            for call in draw_text.call_args_list))
        self.press(pg.K_m)
        self.assertEqual(self.game.state, State.MENU)
        self.assertIs(self.session.level, LEVELS[0])
        self.assertEqual(self.session.elapsed, 0)

    def test_r_restarts_the_current_phase_from_pause_and_results(self):
        self.start(pg.K_1)
        self.game.campaign.advance()
        self.game.campaign.advance()
        for state in (State.PAUSE, State.LOST, State.WON):
            with self.subTest(state=state):
                previous = self.session
                self.game.state = state
                self.press(pg.K_r)
                self.assertEqual(self.game.state, State.PLAY)
                self.assertIsNot(self.session, previous)
                self.assertIs(self.session.level, LEVELS[2])
                self.assertEqual(self.session.difficulty, DIFFICULTIES[pg.K_1])
                self.assertEqual(self.session.elapsed, 0)
        self.game.campaign.advance()
        previous = self.session
        self.game.state = State.WON
        self.press(pg.K_r)
        self.assertIsNot(self.session, previous)
        self.assertIs(self.session.level, LEVELS[-1])

    def test_victory_previews_the_enemies_of_the_next_phase_once(self):
        self.start()
        renderer = self.game.renderer
        for level_index, expected in enumerate((
            ['Enforcer', 'Ronin', 'Sentinel'],
            ['Enforcer', 'Ronin', 'Sentinel', 'Bulwark'],
            ['Enforcer', 'Ronin', 'Sentinel', 'Bulwark', 'Hunter'],
            [],
        )):
            with self.subTest(level=level_index + 1):
                self.session.combat.enemies.clear()
                with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
                    renderer.draw(self.game.campaign, State.WON)
                enemy_names = {'Enforcer', 'Ronin', 'Sentinel', 'Bulwark', 'Hunter'}
                labels = [call.args[0] for call in draw_text.call_args_list if call.args[0] in enemy_names]
                self.assertEqual(labels, expected)
                self.game.campaign.advance()

    def test_kurogane_narrative_appears_during_briefing_and_victories(self):
        renderer = self.game.renderer
        self.press(pg.K_RETURN, pg.K_RETURN)
        self.assertEqual(self.game.state, State.PROLOGUE)
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        lines = [call.args[0] for call in draw_text.call_args_list]
        self.assertIn('AWAKENING', lines)
        self.assertTrue(any('a origem desses núcleos é sigilosa' in line.casefold() for line in lines))
        self.assertFalse(any('WASD' in line for line in lines))
        self.press(pg.K_RETURN)
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        lines = [call.args[0] for call in draw_text.call_args_list]
        self.assertIn('> COMANDO RECUSADO', lines)
        self.assertTrue(any('WASD' in line for line in lines))
        self.press(pg.K_RETURN)
        for index, line in enumerate((
            'Seu corpo é propriedade da Kurogane Tech.',
            'ORDEM ATUALIZADA: NEUTRALIZAR N-01.',
            'ORIGEM: HUMANA             CONSENTIMENTO: NÃO REGISTRADO',
            '> Não.',
        )):
            self.session.combat.enemies.clear()
            if self.session.level.shutdown_terminal is not None:
                self.session.player.pos = V(self.session.level.shutdown_terminal)
                self.press(pg.K_e)
            self.session.player.pos = V(self.session.level.exit.center)
            self.update()
            self.assertEqual(self.game.state, State.WON)
            with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
                renderer.draw(self.game.campaign, self.game.state)
            self.assertIn(line, [call.args[0] for call in draw_text.call_args_list])
            if index == 3:
                self.assertIn('NÚCLEO DE CONTROLE: DESATIVADO',
                              [call.args[0] for call in draw_text.call_args_list])
            self.press(pg.K_RETURN)
            if index < 3:
                self.assertEqual(self.game.state, State.INTERLUDE)
                with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
                    renderer.draw(self.game.campaign, self.game.state)
                chapter = ('REBELLION', 'REVELATION', 'LIBERATION')[index]
                self.assertIn(chapter, [call.args[0] for call in draw_text.call_args_list])
                self.press(pg.K_RETURN)
        self.assertEqual(self.game.state, State.EPILOGUE)
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        self.assertIn('DO LADO DE FORA', [call.args[0] for call in draw_text.call_args_list])
        self.press(pg.K_RETURN)
        self.assertEqual(self.game.state, State.DEMO_END)
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        self.assertIn('FIM DA DEMO', [call.args[0] for call in draw_text.call_args_list])
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.state, State.EPILOGUE)

    def test_projectile_death_shows_cover_and_parry_tips(self):
        self.start()
        self.session.combat.bullets.append(Bullet(self.session.player.pos, (0, 0)))
        self.update()
        self.assertEqual(self.game.state, State.LOST)
        self.assertIs(self.session.death_cause, HitSource.PROJECTILE)
        renderer = self.game.renderer
        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
            renderer.draw(self.game.campaign, self.game.state)
        lines = [call.args[0] for call in draw_text.call_args_list]
        self.assertTrue(any('cobertura' in line for line in lines))
        self.assertTrue(any('corte o projetil' in line for line in lines))
        self.press(pg.K_RETURN)
        self.assertIsNone(self.session.death_cause)

    def test_defeat_shows_the_current_phase_hint(self):
        self.start()
        renderer = self.game.renderer
        for index, enemy_name in ((2, 'Bulwark'), (3, 'Hunter')):
            with self.subTest(enemy=enemy_name):
                while self.game.campaign.level_index < index:
                    self.game.campaign.advance()
                self.game.state = State.PLAY
                self.session.combat.bullets.append(Bullet(self.session.player.pos, (0, 0)))
                self.update()
                self.assertEqual(self.game.state, State.LOST)
                with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
                    renderer.draw(self.game.campaign, self.game.state)
                lines = [call.args[0] for call in draw_text.call_args_list]
                self.assertIn(LEVELS[index].hint, lines)
                self.assertTrue(any(enemy_name in line for line in lines))

    def test_audio_without_mixer(self):
        pg.mixer.quit()
        audio = Audio()
        self.assertFalse(audio.sounds)
        audio.start_music()
        audio.play('dash')

    def test_every_archetype_dies_to_one_valid_hit_and_bulwark_blocks_frontally(self):
        self.start(pg.K_3)
        for kind in (Enforcer, Ronin, Sentinel, Bulwark, Hunter):
            with self.subTest(kind=kind.__name__):
                enemy = kind(115, 130, 0, self.session.difficulty)
                self.session.combat.enemies[:] = [enemy]
                if kind is Bulwark:
                    self.attack((75, 130), (115, 130))
                    self.assertEqual(self.session.combat.enemies, [enemy])
                self.attack((155, 130), (115, 130))
                self.assertFalse(self.session.combat.enemies)
                self.assertEqual(self.session.effects.hitstop, HITSTOP)

    def test_sentinel_tracks_before_windup_and_locks_its_shot(self):
        self.start(pg.K_3)
        sentinel = Sentinel(100, 480, 0, self.session.difficulty)
        self.session.combat.enemies[:] = [sentinel]
        self.session.player.pos = V(150, 480)
        self.update(.01)
        self.assertGreater(sentinel.windup, 0)
        self.assertFalse(self.session.combat.bullets)
        self.game.renderer.draw(self.game.campaign, self.game.state)
        self.session.player.pos = V(150, 420)
        self.update(sentinel.windup)
        [bullet] = self.session.combat.bullets
        self.assertEqual(bullet.vel, V(465 * 1.50, 0))

    def test_melee_windups_can_be_dodged(self):
        self.start(pg.K_3)
        for kind in (Ronin, Hunter):
            for dodge in (False, True):
                with self.subTest(kind=kind.__name__, dodge=dodge):
                    self.game.campaign.retry()
                    self.game.state = State.PLAY
                    enemy = kind(100, 480, 0, self.session.difficulty)
                    self.session.combat.enemies[:] = [enemy]
                    self.session.player.pos = V(140, 480)
                    self.update(.01)
                    self.assertGreater(enemy.windup, 0)
                    self.assertEqual(self.game.state, State.PLAY)
                    self.game.renderer.draw(self.game.campaign, self.game.state)
                    if dodge:
                        self.session.player.pos = V(140, 430)
                    for _ in range(35):
                        self.update(.02)
                    self.assertEqual(self.game.state, State.PLAY if dodge else State.LOST)
                    self.assertIs(self.session.death_cause, None if dodge else HitSource.MELEE)
                    if not dodge:
                        renderer = self.game.renderer
                        with patch.object(renderer, 'text', wraps=renderer.text) as draw_text:
                            renderer.draw(self.game.campaign, self.game.state)
                        self.assertTrue(any('esquive para o lado' in call.args[0]
                                            for call in draw_text.call_args_list))

    def test_parry_hitstop_shake_audio_trails_and_dash_invulnerability(self):
        self.start()
        enemy = Enforcer(140, 480, 10, self.session.difficulty)
        self.session.combat.enemies[:] = [enemy]
        self.session.combat.bullets[:] = [Bullet((135, 480), (0, 0))]
        effects = self.session.effects
        self.assertTrue((ROOT / 'assets' / 'Level3.mp3').is_file())
        self.assertTrue(pg.mixer.music.get_busy())
        self.assertEqual(set(self.game.audio.sounds), {'slash', 'shot', 'dash', 'parry', 'kill', 'death'})
        with patch.object(self.game.audio, 'play', wraps=self.game.audio.play) as audio:
            self.attack((100, 480), (170, 480))
            self.assertEqual([call.args[0] for call in audio.call_args_list], ['slash', 'parry', 'kill'])
            self.assertEqual(len(effects.particles), 28)
            self.assertEqual(effects.shake_strength, 4)
            self.update(.03)
            self.assertEqual(self.session.elapsed, 0)
            self.update(.02)
            self.assertAlmostEqual(self.session.elapsed, .005)
            self.game.renderer.draw(self.game.campaign, self.game.state)
            with patch.object(pg.key, 'get_pressed', return_value=self.keys):
                self.press(pg.K_LSHIFT)
            self.session.combat.bullets[:] = [Bullet((110, 480), (0, 0))]
            self.update()
            self.assertEqual(self.game.state, State.PLAY)
            self.assertTrue(effects.afterimages)
            self.assertEqual(audio.call_args.args, ('dash',))
            self.game.renderer.draw(self.game.campaign, self.game.state)
        effects.update(.3)
        self.assertFalse(effects.afterimages or effects.particles or effects.shake)
