import pygame as pg

from game.difficulty import DEFAULT_DIFFICULTY, DIFFICULTIES
from game.settings import CYAN, H, PINK, W, WHITE
from game.states import State
from systems.combat import HitSource
from ui.arena import tint


TITLES = {
    State.MENU: 'NEON//BREACH',
    State.DIFFICULTY: 'DIFICULDADE',
    State.BRIEFING: 'BRIEFING',
    State.LOST: 'SINAL PERDIDO',
    State.WON: 'BREACH COMPLETE',
    State.PAUSE: 'PAUSADO',
}
TITLE_Y = {State.MENU: 225, State.DIFFICULTY: 190, State.BRIEFING: 120}
DEATH_TIPS = {
    HitSource.PROJECTILE: (
        'Use as paredes como cobertura quando varios guardas estiverem mirando.',
        'Segure Espaco para ganhar tempo e corte o projetil quando ele estiver perto.',
    ),
    HitSource.MELEE: (
        'Quando a linha do ataque aparecer, esquive para o lado.',
        'Use Shift para escapar e ataque enquanto o inimigo se recupera.',
    ),
}


def draw_screen(ui, session, state, next_level, selected_difficulty):
    overlay = pg.Surface((W, H), pg.SRCALPHA)
    overlay.fill((4, 8, 18, 218))
    ui.screen.blit(overlay, (0, 0))
    ui.motion.draw(ui.screen, state)
    color = PINK if state == State.LOST else CYAN
    title_y = TITLE_Y.get(state, 140)
    if state == State.MENU:
        ui.text(TITLES[state], W//2+3, title_y+5, tint(CYAN, .29), ui.logo, True)
        ui.text(TITLES[state], W//2, title_y, WHITE, ui.logo, True)
    else:
        ui.text(TITLES[state], W//2, title_y, color, ui.big, True)
    if state == State.MENU:
        ui.text('One blade. One life. No second chances.', W//2, 290, WHITE, ui.small, True)
        button = pg.Rect(0, 0, 212, 38)
        button.center = (W//2, 375)
        pg.draw.rect(ui.screen, (12,34,43), button, border_radius=3)
        pg.draw.rect(ui.screen, tint(CYAN, .58), button, 1, border_radius=3)
        ui.text('ENTER - iniciar', W//2, 375, CYAN, ui.font, True)
        ui.text('Q - sair', W//2, 415, WHITE, ui.small, True)
        return
    if state == State.DIFFICULTY:
        for i, (key, difficulty) in enumerate(DIFFICULTIES.items(), 1):
            default = key == DEFAULT_DIFFICULTY
            label = f'{i} - {difficulty.name}' + (' [padrao]' if default else '')
            color = CYAN if key == selected_difficulty else WHITE
            if key == selected_difficulty:
                row = pg.Rect(0, 0, 340, 33)
                row.center = (W//2, 265+i*42)
                pg.draw.rect(ui.screen, (13,34,46), row, border_radius=3)
                pg.draw.line(ui.screen, CYAN, row.topleft, row.bottomleft, 2)
            ui.text(label, W//2, 265+i*42, color, ui.font, True)
        ui.text('ENTER - confirmar', W//2, 430, CYAN, ui.small, True)
        ui.text('ESC - voltar', W//2, 465, WHITE, ui.small, True)
        return
    if state == State.BRIEFING:
        lines = [
            'Infiltre a corporacao. Elimine 6 guardas. Alcance a saida.',
            'WASD - mover  |  Mouse - mirar',
            'Clique esquerdo - katana / aparar projeteis',
            'SHIFT - dash invulneravel  |  ESPACO - desacelerar',
            'ESC - pausar  |  Um tiro pode matar voce.',
        ]
        ui.text('ENTER - entrar na arena  |  ESC - voltar', W//2, 510, WHITE, ui.font, True)
    elif state == State.PAUSE:
        lines = ['ESC ou ENTER - continuar', 'R - reiniciar fase  |  Q - sair']
    else:
        total = len(session.level.enemies)
        lines = [f'Tempo: {session.elapsed:.1f}s | Alvos eliminados: {total-len(session.combat.enemies)}/{total}']
        if state == State.WON and next_level is not None:
            ui.text(lines[0], W//2, 230, WHITE, ui.font, True)
            ui.text(f'Proxima fase: {next_level.name}', W//2, 268, WHITE, ui.font, True)
            ui.text(next_level.hint, W//2, 306, WHITE, ui.font, True)
            draw_enemy_previews(ui, next_level, session.difficulty)
            ui.text('ENTER - avancar  |  R - repetir fase', W//2, 485, WHITE, ui.font, True)
            ui.text('M - menu  |  Q - sair', W//2, 523, WHITE, ui.font, True)
            return
        elif state == State.WON:
            lines.extend(['Campanha concluida', 'ENTER ou R - repetir fase'])
        else:
            tips = DEATH_TIPS.get(session.death_cause)
            if tips:
                ui.text(lines[0], W//2, 230, WHITE, ui.font, True)
                ui.text('DICAS PARA A PROXIMA TENTATIVA', W//2, 300, CYAN, ui.small, True)
                for i, tip in enumerate(tips):
                    ui.text(tip, W//2, 335+i*30, WHITE, ui.small, True)
                if session.level.hint:
                    ui.text(session.level.hint, W//2, 395, CYAN, ui.small, True)
                ui.text('ENTER ou R - tentar novamente', W//2, 440, WHITE, ui.font, True)
                ui.text('M - menu  |  Q - sair', W//2, 478, WHITE, ui.font, True)
                return
            lines.append('ENTER ou R - tentar novamente')
        lines.append('M - menu  |  Q - sair')
    for i, line in enumerate(lines):
        ui.text(line, W//2, 230+i*38, WHITE, ui.font, True)


def draw_enemy_previews(ui, level, difficulty):
    kinds = tuple(dict.fromkeys(kind for kind, *_ in level.enemies))
    spacing = 140
    for index, kind in enumerate(kinds):
        x = (W - (len(kinds)-1)*spacing)//2 + index*spacing
        icon = pg.Surface((64, 64), pg.SRCALPHA)
        enemy = kind(32, 32, 1, difficulty)
        enemy.draw(icon, pg.Vector2(0, 32), ())
        preview = pg.transform.smoothscale(icon, (96, 96))
        ui.screen.blit(preview, preview.get_rect(center=(x, 380)))
        ui.text(kind.__name__, x, 430, enemy.color, ui.small, True)
