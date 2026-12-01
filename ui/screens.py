import pygame as pg

from game.difficulty import DEFAULT_DIFFICULTY, DIFFICULTIES
from game.settings import CYAN, H, PINK, W, WHITE
from game.states import State
from systems.combat import HitSource
from ui.arena import tint
from ui.lore import EPILOGUE, draw_lore, draw_story_page
from ui.text_layout import fit_text
from ui.transmissions import AFTER_LEVEL, OPENING, draw_transmission


TITLES = {
    State.MENU: 'NEON//BREACH',
    State.CONTROLS: 'CONTROLES',
    State.DIFFICULTY: 'DIFICULDADE',
    State.BRIEFING: 'BRIEFING',
    State.LOST: 'SINAL PERDIDO',
    State.WON: 'BREACH COMPLETE',
    State.PAUSE: 'PAUSADO',
}
TITLE_Y = {State.MENU: 225, State.DIFFICULTY: 190, State.BRIEFING: 120, State.WON: 132}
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
    if state == State.PROLOGUE:
        draw_lore(ui, session.level, prologue=True)
        return
    if state == State.INTERLUDE:
        draw_lore(ui, next_level, prologue=False)
        return
    if state == State.EPILOGUE:
        draw_story_page(ui, *EPILOGUE, action='continuar')
        return
    if state == State.DEMO_END:
        ui.text('NEON//BREACH', W//2, 180, CYAN, ui.logo, True)
        ui.text('FIM DA DEMO', W//2, 288, WHITE, ui.big, True)
        ui.text('Obrigado por jogar.', W//2, 355, WHITE, ui.font, True)
        ui.text('ENTER - voltar ao menu  |  Q - sair', W//2, 470, CYAN, ui.small, True)
        ui.text('ESC - reler epílogo', W//2, 506, WHITE, ui.small, True)
        return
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
        ui.text('C - ver controles', W//2, 425, WHITE, ui.small, True)
        ui.text('Q - sair', W//2, 459, WHITE, ui.small, True)
        ui.text('WASD mover  ·  Mouse mirar  ·  Clique esquerdo katana/aparo  ·  Shift dash  ·  Espaço foco  ·  Esc pausa',
                W//2, 506, WHITE, ui.compact, True)
        return
    if state == State.CONTROLS:
        draw_controls(ui)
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
        draw_transmission(ui, pg.Rect(64, 194, 442, 216), OPENING)
        ui.text('N-01 / PROTOCOLO DE FUGA', 522, 205, CYAN, ui.font)
        lines = [
            'Elimine os 6 guardas e alcance a saída.',
            'WASD — mover  |  Mouse — mirar',
            'Clique esquerdo — katana / aparar',
            'Shift — dash invulnerável',
            'Espaço — desacelerar  |  Esc — pausar',
            'Um tiro pode matar você.',
        ]
        for line, font, offset in fit_text(lines, (ui.small, ui.compact), 374, 205, paragraph_gap=6):
            ui.text(line, 522, 247+offset, WHITE, font)
        ui.text('ENTER - entrar na arena  |  ESC - voltar', W//2, 482, WHITE, ui.font, True)
        return
    elif state == State.PAUSE:
        lines = ['ESC ou ENTER - continuar', 'R - reiniciar fase',
                 'M - voltar ao menu  |  Q - sair']
    else:
        total = len(session.level.enemies)
        lines = [f'Tempo: {session.elapsed:.1f}s | Alvos eliminados: {total-len(session.combat.enemies)}/{total}']
        if state == State.WON:
            draw_victory(ui, session, next_level, lines[0])
            return
        else:
            tips = DEATH_TIPS.get(session.death_cause)
            if tips:
                ui.text(lines[0], W//2, 230, WHITE, ui.font, True)
                ui.text('DICAS PARA A PROXIMA TENTATIVA', W//2, 300, CYAN, ui.small, True)
                fonts = (ui.small, ui.compact)
                for tip, font, offset in fit_text(tips, fonts, W-140, 65, paragraph_gap=7):
                    ui.text(tip, W//2, 326+offset, WHITE, font, True)
                if session.level.hint:
                    for line, font, offset in fit_text((session.level.hint,), fonts, W-140, 42):
                        ui.text(line, W//2, 400+offset, CYAN, font, True)
                ui.text('ENTER ou R - tentar novamente', W//2, 440, WHITE, ui.font, True)
                ui.text('M - menu  |  Q - sair', W//2, 478, WHITE, ui.font, True)
                return
            lines.append('ENTER ou R - tentar novamente')
        lines.append('M - menu  |  Q - sair')
    for i, line in enumerate(lines):
        ui.text(line, W//2, 230+i*38, WHITE, ui.font, True)


def draw_controls(ui):
    columns = (
        ('NA ARENA', (
            ('WASD', 'Mover'),
            ('Mouse', 'Mirar'),
            ('Clique esquerdo', 'Katana e aparo'),
            ('Shift', 'Dash invulnerável'),
            ('Espaço', 'Desacelerar o tempo'),
            ('E', 'Desligar núcleo (última fase)'),
        )),
        ('NOS MENUS', (
            ('C', 'Ver controles no menu inicial'),
            ('1 / 2 / 3', 'Selecionar dificuldade'),
            ('Enter', 'Confirmar / avançar / retomar'),
            ('Esc', 'Voltar, pausar ou continuar'),
            ('R', 'Reiniciar (pausa/resultado)'),
            ('M', 'Menu (pausa/resultados/fim)'),
            ('Q', 'Sair do jogo fora da arena'),
        )),
    )
    for x, (heading, bindings) in zip((62, 494), columns):
        panel = pg.Rect(x, 194, 404, 277)
        pg.draw.rect(ui.screen, (10, 21, 32), panel, border_radius=4)
        pg.draw.rect(ui.screen, tint(CYAN, .38), panel, 1, border_radius=4)
        ui.text(heading, x+16, 210, CYAN, ui.small)
        for index, (key, action) in enumerate(bindings):
            y = 242+index*32
            ui.text(f'{key} — {action}', x+16, y, WHITE, ui.small)
    ui.text('ESC - voltar ao menu', W//2, 518, WHITE, ui.font, True)


def draw_victory(ui, session, next_level, score_line):
    ui.text(score_line, W//2, 187, WHITE, ui.small, True)
    message = AFTER_LEVEL.get(session.level.name)
    if next_level is None:
        if message:
            draw_transmission(ui, pg.Rect(208, 218, 544, 209), message)
        ui.text('Campanha concluída', W//2, 462, CYAN, ui.font, True)
        ui.text('ENTER - ler epílogo  |  R - repetir fase', W//2, 510, WHITE, ui.font, True)
    else:
        if message:
            draw_transmission(ui, pg.Rect(164, 213, 632, 123), message)
        ui.text(f'Próxima fase: {next_level.name}', W//2, 356, WHITE, ui.font, True)
        for line, font, offset in fit_text((next_level.hint,), (ui.small, ui.compact), W-150, 38):
            ui.text(line, W//2, 384+offset, WHITE, font, True)
        draw_enemy_previews(ui, next_level, session.difficulty)
        ui.text('ENTER - avançar  |  R - repetir fase', W//2, 513, WHITE, ui.font, True)
    ui.text('M - menu  |  Q - sair', W//2, 548, WHITE, ui.font, True)


def draw_enemy_previews(ui, level, difficulty):
    kinds = tuple(dict.fromkeys(kind for kind, *_ in level.enemies))
    spacing = 140
    for index, kind in enumerate(kinds):
        x = (W - (len(kinds)-1)*spacing)//2 + index*spacing
        icon = pg.Surface((64, 64), pg.SRCALPHA)
        enemy = kind(32, 32, 1, difficulty)
        enemy.draw(icon, pg.Vector2(0, 32), ())
        preview = pg.transform.smoothscale(icon, (74, 74))
        ui.screen.blit(preview, preview.get_rect(center=(x, 439)))
        ui.text(kind.__name__, x, 479, enemy.color, ui.small, True)
