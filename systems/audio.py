import logging
import math
import os
import random
import sys
from array import array
from pathlib import Path
from tempfile import gettempdir

import pygame as pg

from game.settings import ROOT

LOGGER = logging.getLogger(__name__)
MUSIC_PATH = ROOT / 'assets' / 'Level3.mp3'


def audio_warning(message):
    LOGGER.warning(message)
    if sys.stderr is None:
        # Windows builds use the windowed bootloader and may have no console.
        directory = Path(os.environ.get('LOCALAPPDATA') or gettempdir()) / 'NeonBreach'
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / 'audio.log').open('a', encoding='utf-8') as log:
                log.write(message + '\n')
        except OSError:
            pass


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


class Audio:
    def __init__(self):
        self.sounds = {}
        if not pg.mixer.get_init():
            audio_warning('Áudio indisponível: o mixer SDL não foi inicializado. O jogo seguirá sem som.')
            return
        try:
            self.sounds = make_sounds()
        except pg.error as error:
            audio_warning(f'Falha ao criar os efeitos sonoros: {error}')

    def start_music(self):
        if not pg.mixer.get_init():
            return
        try:
            pg.mixer.music.load(str(MUSIC_PATH))
            pg.mixer.music.set_volume(.20)
            pg.mixer.music.play(-1)
        except (pg.error, OSError) as error:
            audio_warning(f'Falha ao carregar ou reproduzir a trilha {MUSIC_PATH}: {error}')

    def play(self, name):
        sound = self.sounds.get(name)
        if sound:
            sound.play()
