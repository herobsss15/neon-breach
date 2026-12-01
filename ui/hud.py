import pygame as pg

from game.settings import AMBER, CYAN, PINK, W, WHITE
from ui.arena import tint


def draw_hud(ui, session, level_index):
    screen = ui.screen
    player = session.player
    remaining = len(session.combat.enemies)
    accent = ui.arena.sector(session.level).accent
    pg.draw.rect(screen, (12, 18, 30), (0, 0, W, 75))
    pg.draw.line(screen, tint(accent, .65), (24, 74), (W-24, 74), 1)
    pg.draw.rect(screen, accent, (24, 74, 94, 2))
    ui.text(f'{level_index+1:02} / {session.level.name.upper()}', 24, 13, accent, ui.small)
    ui.text(f'ALVOS: {remaining}   TEMPO: {session.elapsed:05.1f}s', 350, 13)
    ui.text('DASH', 24, 47, WHITE, ui.small)
    ui.text('FOCO', 310, 47, WHITE, ui.small)
    for x, ratio in ((90, 1-player.cooldown/player.dash_cooldown), (375, player.focus)):
        pg.draw.rect(screen, (48, 58, 75), (x, 49, 150, 9))
        width = int(150 * max(0, min(1, ratio)))
        pg.draw.rect(screen, CYAN, (x, 49, width, 9))
    if session.exit_ready:
        gate_label, gate_color = 'SAIDA LIBERADA', CYAN
    elif remaining:
        gate_label, gate_color = 'VIDA: 1', PINK
    else:
        gate_label, gate_color = 'DESLIGUE O NÚCLEO', AMBER
    ui.text(gate_label, 700, 47, gate_color, ui.small)
