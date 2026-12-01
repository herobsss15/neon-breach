import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame as pg

from entities.bullet import Bullet
from entities.player import Player
from game.core import Game
from game.difficulty import DEFAULT_DIFFICULTY, DIFFICULTIES
from game.settings import ARENA
from game.states import State
from systems.audio import Audio
from systems.combat import Combat, HitSource
from systems.effects import Effects
from ui.text_layout import fit_text


class ProjectileCollisionTests(unittest.TestCase):
    def setUp(self):
        self.wall = pg.Rect(205, 175, 10, 50)
        self.combat = Combat([], (self.wall,), Mock())

    def test_parry_only_reaches_unobstructed_projectiles(self):
        difficulty = DIFFICULTIES[DEFAULT_DIFFICULTY]
        player = Player(difficulty, (180, 200))
        blocked = Bullet((220, 200), (0, 0))
        visible = Bullet((200, 200), (0, 0))
        self.combat.bullets.extend((blocked, visible))
        self.combat.attack(player, 100*difficulty.katana_range, (220, 200), Effects(player.aim))
        self.assertEqual(self.combat.bullets, [blocked])

    def test_player_in_front_of_wall_is_hit(self):
        self.combat.bullets.append(Bullet((150, 200), (1000, 0)))
        self.assertIs(self.combat.update(.08, pg.Vector2(180, 200), False), HitSource.PROJECTILE)
        self.assertFalse(self.combat.bullets)

    def test_wall_in_front_of_player_blocks_the_projectile(self):
        self.combat.bullets.append(Bullet((150, 200), (1000, 0)))
        self.assertIsNone(self.combat.update(.11, pg.Vector2(230, 200), False))
        self.assertFalse(self.combat.bullets)

    def test_projectile_is_consumed_without_damage_during_dash(self):
        self.combat.bullets.append(Bullet((150, 200), (1000, 0)))
        self.assertIsNone(self.combat.update(.08, pg.Vector2(180, 200), True))
        self.assertFalse(self.combat.bullets)

    def test_player_is_hit_before_projectile_leaves_arena(self):
        self.combat.bullets.append(Bullet((ARENA.right-80, 200), (1000, 0)))
        hit = self.combat.update(.10, pg.Vector2(ARENA.right-12, 200), False)
        self.assertIs(hit, HitSource.PROJECTILE)
        self.assertFalse(self.combat.bullets)


class ReleasePresentationTests(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.addCleanup(pg.quit)

    def test_initial_screen_shows_combat_controls(self):
        renderer = self.game.renderer
        with patch.object(renderer, 'text', wraps=renderer.text) as draw:
            renderer.draw(self.game.campaign, State.MENU)
        lines = [call.args[0] for call in draw.call_args_list]
        self.assertTrue(any(all(word in line for word in ('WASD', 'Mouse', 'Shift', 'Espaço', 'Esc'))
                            for line in lines))

    def test_wrapping_keeps_accents_and_all_words(self):
        font = self.game.renderer.small
        text = 'Núcleo biológico: conexão encerrada por decisão da unidade.'
        width = font.size('por decisão da')[0]
        rendered = list(fit_text((text,), (font,), width, 180))
        self.assertGreater(len(rendered), 1)
        self.assertEqual(' '.join(line for line, _, _ in rendered), text)
        self.assertTrue(all(font.size(line)[0] <= width for line, _, _ in rendered))

    def test_missing_music_is_reported_without_disabling_effects(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'Level3.mp3'
            with patch('systems.audio.MUSIC_PATH', path), self.assertLogs('systems.audio', 'WARNING') as logs:
                self.game.audio.start_music()
        self.assertIn(str(path), logs.output[0])
        self.assertIn('dash', self.game.audio.sounds)
        self.game.audio.play('dash')

    def test_audio_diagnostic_can_be_written_without_a_console(self):
        pg.mixer.quit()
        with TemporaryDirectory() as directory:
            with patch.dict(os.environ, {'LOCALAPPDATA': directory}), patch('sys.stderr', None):
                with self.assertLogs('systems.audio', 'WARNING'):
                    Audio()
            diagnostic = Path(directory, 'NeonBreach', 'audio.log').read_text(encoding='utf-8')
        self.assertIn('mixer SDL não foi inicializado', diagnostic)
