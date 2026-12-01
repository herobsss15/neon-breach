from dataclasses import dataclass

import pygame as pg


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
